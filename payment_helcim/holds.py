# SPDX-License-Identifier: AGPL-3.0-or-later
"""Card holds for frappe-auction's "Authorize at Bid" (the contract in frappe-auction's ``auction/holds.py``): a
HelcimPay.js preauthorisation, captured later for at most its amount, or reversed. Helcim captures a
preauthorisation within 7 days; ``helcim_client.HOLD_DAYS`` leaves a day for settling.

Each hold is an Integration Request (service ``Helcim Hold``) holding what the caller asked for: the amount,
currency, payer, the document it is for, and the dotted paths to call once Helcim approves or refuses it. The
HelcimPay.js secret token stays in the cache, as for checkout."""

from collections.abc import Mapping
from typing import TYPE_CHECKING, TypedDict, Unpack, cast

import frappe
from frappe import _
from frappe.integrations.utils import create_request_log
from frappe.utils import flt, get_url
from payment_helcim import helcim_client
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import (
	SESSION_CACHE_PREFIX,
	SESSION_TTL_SECONDS,
	unwrap_event,
)

if TYPE_CHECKING:
	from frappe.integrations.doctype.integration_request.integration_request import IntegrationRequest
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

SERVICE_NAME = "Helcim Hold"
# Captures and reversals made by the auction's scheduler have no buyer request to take an address from.
SERVER_IP = "127.0.0.1"


class HoldRequest(TypedDict):
	"""What frappe-auction's ``get_hold_url`` passes, by keyword (its ``auction/holds.py`` contract)."""

	amount: helcim_client.Amount
	currency: str
	title: str
	description: str
	payer_email: str
	reference_doctype: str
	reference_docname: str
	on_authorized: str
	on_failed: str
	return_url: str


class HoldData(TypedDict):
	"""What ``start`` stores in the Integration Request's data: its amount as text and the gateway."""

	amount: str
	currency: str
	title: str
	description: str
	payer_email: str
	reference_doctype: str
	reference_docname: str
	on_authorized: str
	on_failed: str
	return_url: str
	gateway_settings: str


class HoldSession(TypedDict):
	"""What ``session`` caches under the checkout token."""

	hold_request: str
	secret: str


def start(settings: HelcimSettings, **request: Unpack[HoldRequest]) -> str:
	"""Records a hold request and returns the page where the buyer authorises it."""
	settings.validate_transaction_currency(request["currency"])
	linked = frappe.db.exists("DocType", request["reference_doctype"])
	log = create_request_log(
		{**request, "amount": str(request["amount"]), "gateway_settings": settings.name},
		service_name=SERVICE_NAME,
		status="Queued",
		reference_doctype=request["reference_doctype"] if linked else None,
		reference_docname=request["reference_docname"] if linked else None,
	)
	return get_url(f"/helcim_hold?request={log.name}")


def pending(request_name: str, user: str) -> tuple[IntegrationRequest, HoldData, HelcimSettings]:
	"""The hold request `user` may authorise, its data and its gateway settings."""
	log = frappe.get_doc("Integration Request", request_name)
	if log.integration_request_service != SERVICE_NAME:
		raise frappe.DoesNotExistError
	data: HoldData = frappe.parse_json(log.data)
	if data.get("payer_email") != user:
		raise frappe.PermissionError
	return log, data, cast("HelcimSettings", frappe.get_doc("Helcim Settings", data["gateway_settings"]))


def session(request_name: str, user: str) -> str:
	"""A HelcimPay.js preauthorisation checkout token for the request's own amount (never a client value)."""
	log, data, settings = pending(request_name, user)
	if log.status != "Queued":
		frappe.throw(_("This hold has already been handled."))
	started = helcim_client.initialize(
		settings.get_password("api_token"), flt(data["amount"]), data["currency"], helcim_client.PREAUTH
	)
	token = cast("str", started["checkoutToken"])
	frappe.cache.set_value(
		SESSION_CACHE_PREFIX + token,
		{"hold_request": log.name, "secret": started["secretToken"]},
		expires_in_sec=SESSION_TTL_SECONDS,
	)
	return token


def confirm(
	request_name: str, checkout_token: str, event_message: str | Mapping[str, object], user: str
) -> dict[str, object]:
	"""Checks a HelcimPay.js SUCCESS response for the request (hash, approved preauth, amount, currency), then
	tells the caller either way."""
	log, data, _settings = pending(request_name, user)
	cached: HoldSession | None = cast(
		"HoldSession | None", frappe.cache.get_value(SESSION_CACHE_PREFIX + checkout_token)
	)
	transaction, received_hash = unwrap_event(event_message)
	result = cast("helcim_client.Transaction", transaction)  # read after is_valid_response
	ok = (
		log.status == "Queued"
		and bool(cached)
		and cached["hold_request"] == log.name
		and helcim_client.is_valid_response(transaction, received_hash, cached["secret"])
		and str(result.get("status", "")).upper() == helcim_client.APPROVED
		and str(result.get("type", "")).lower() == helcim_client.PREAUTH
		and flt(result.get("amount"), 2) == flt(data["amount"], 2)
		and str(result.get("currency", "")).upper() == data["currency"].upper()
	)
	if not ok:
		if log.status == "Queued":
			log.db_set({"status": "Failed", "error": "Helcim response rejected"}, update_modified=False)
			frappe.get_attr(data["on_failed"])(
				data["reference_docname"], _("Your card didn't authorise the amount.")
			)
		return {
			"ok": False,
			"error": _("Your card didn't authorise the amount."),
			"return_url": data["return_url"],
		}
	transaction_id = str(result["transactionId"])
	frappe.cache.delete_value(SESSION_CACHE_PREFIX + checkout_token)
	log.db_set(
		{"status": "Authorized", "output": frappe.as_json({"transaction_id": transaction_id})},
		update_modified=False,
	)
	frappe.get_attr(data["on_authorized"])(data["reference_docname"], transaction_id)
	return {"ok": True, "return_url": data["return_url"]}


def release(settings: HelcimSettings, transaction_id: str) -> None:
	helcim_client.reverse(
		settings.get_password("api_token"), transaction_id, frappe.local.request_ip or SERVER_IP
	)


def capture(settings: HelcimSettings, transaction_id: str, amount: helcim_client.Amount) -> str:
	result = helcim_client.capture(
		settings.get_password("api_token"), transaction_id, amount, frappe.local.request_ip or SERVER_IP
	)
	return str(result.get("transactionId") or transaction_id)
