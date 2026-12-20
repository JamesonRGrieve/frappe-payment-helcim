# SPDX-License-Identifier: AGPL-3.0-or-later
"""Saved cards: a customer saves a card in Helcim's own window, the site charges it later while nobody is there, and
forgets it on request. The card's number never reaches this site: Helcim keeps the card, and the caller keeps the
reference ``confirm`` hands it (Helcim's customer code and card token, which work for this account alone).

The contract every Zephyrex gateway implements on its settings (``get_card_url``, ``charge_card``, ``forget_card``):

- ``get_card_url(**CardRequest)`` returns the page where the customer saves the card. Whoever holds the link can use
  it, as with a Payment Request's, so it carries a secret and lasts ``LINK_DAYS``. The caller gets
  ``on_saved(reference_docname, SavedCard)``, or ``on_failed(reference_docname, reason)`` once the window was opened
  ``MAX_SESSIONS`` times without a card saved.
- ``charge_card`` answers ``paid``, ``declined`` or ``unknown``. A charge is known by its ``charge_reference`` and is
  never taken twice: after ``unknown`` the caller asks again with the same one and learns how it ended. A new try after
  ``declined`` needs a new one.
- ``forget_card`` ends it at the gateway. Forgetting a card twice is harmless.

Helcim forgets an idempotency key after five minutes, so each charge carries its reference as the number of the invoice
Helcim makes for it, and Helcim is asked for that invoice's transactions before anything is charged."""

from __future__ import annotations

import calendar
import hmac
from collections.abc import Callable, Mapping
from datetime import date
from typing import TYPE_CHECKING, Literal, NotRequired, TypedDict, Unpack, cast
from urllib.parse import urlencode

import frappe
from frappe import _
from frappe.integrations.utils import create_request_log
from frappe.utils import add_days, get_datetime, get_url, now_datetime
from payment_helcim import helcim_client
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import (
	SESSION_CACHE_PREFIX,
	SESSION_TTL_SECONDS,
	unwrap_event,
)

if TYPE_CHECKING:
	from frappe.integrations.doctype.integration_request.integration_request import IntegrationRequest
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

SERVICE_NAME = "Helcim Card"
# A charge taken, kept so Helcim's webhook about it is recognised.
CHARGE_SERVICE = "Helcim Card Charge"
QUEUED = "Queued"
LINK_DAYS = 7
MAX_SESSIONS = 10
REFERENCE_SEPARATOR = "|"
# The site's scheduler makes the charges: there is no visitor to take an address from.
SERVER_IP = "127.0.0.1"
CENTURY = 2000
BRANDS = {
	"VI": "Visa",
	"MC": "Mastercard",
	"AX": "American Express",
	"DI": "Discover",
	"DCI": "Diners Club",
	"JCB": "JCB",
	"UP": "UnionPay",
}


class CardRequest(TypedDict):
	"""What ``get_card_url`` takes, by keyword. ``currency`` is the one the card will be charged in."""

	title: str
	description: str
	currency: str
	payer_name: str
	payer_email: str
	reference_doctype: str
	reference_docname: str
	on_saved: str
	on_failed: str
	return_url: str


class CardData(CardRequest):
	"""What ``start`` stores on the Integration Request."""

	key: str
	gateway_settings: str


class SavedCard(TypedDict):
	"""A saved card as the caller keeps it. ``expires_on`` is the last day it works, or empty when unknown."""

	reference: str
	brand: str
	last_four: str
	expires_on: str


class CardCharge(TypedDict):
	"""How a charge ended: ``payment_reference`` refunds it, ``reason`` says why it was declined."""

	status: Literal["paid", "declined", "unknown"]
	payment_reference: str
	reason: str


class SaveResult(TypedDict):
	"""What the page gets: where to go, or what went wrong."""

	ok: bool
	error: NotRequired[str]
	return_url: NotRequired[str]


class CardSession(TypedDict):
	"""What ``session`` caches under the checkout token."""

	card_request: str
	secret: str


def start(settings: HelcimSettings, **request: Unpack[CardRequest]) -> str:
	"""Records the request and returns the page where the customer saves the card."""
	settings.validate_transaction_currency(request["currency"])
	key = frappe.generate_hash(length=32)
	linked = frappe.db.exists("DocType", request["reference_doctype"])
	log = create_request_log(
		{**request, "key": key, "gateway_settings": settings.name},
		service_name=SERVICE_NAME,
		status=QUEUED,
		reference_doctype=request["reference_doctype"] if linked else None,
		reference_docname=request["reference_docname"] if linked else None,
	)
	return get_url(f"/helcim_card?{urlencode({'request': str(log.name), 'key': key})}")


def pending(request_name: str, key: str) -> tuple[IntegrationRequest, CardData, HelcimSettings]:
	"""The request the link is for, or the same not-found for a wrong name, a wrong key and an old link."""
	if not frappe.db.exists(
		"Integration Request", {"name": request_name, "integration_request_service": SERVICE_NAME}
	):
		raise frappe.DoesNotExistError
	log = frappe.get_doc("Integration Request", request_name, for_update=True)
	data = cast("CardData", frappe.parse_json(log.data))
	expired = add_days(get_datetime(log.creation), LINK_DAYS) < now_datetime()
	if expired or not hmac.compare_digest(data["key"].encode(), key.encode()):
		raise frappe.DoesNotExistError
	return log, data, cast("HelcimSettings", frappe.get_doc("Helcim Settings", data["gateway_settings"]))


def sessions(log: IntegrationRequest) -> int:
	return int(cast("dict[str, int]", frappe.parse_json(log.output or "{}") or {}).get("sessions") or 0)


def session(request_name: str, key: str) -> str | None:
	"""A HelcimPay.js checkout token that checks and keeps a card without charging it; None once the link has ended."""
	log, data, settings = pending(request_name, key)
	if log.status != QUEUED:
		return None
	count = sessions(log) + 1
	if count > MAX_SESSIONS:
		log.db_set("status", "Failed", update_modified=False)
		tell(data["on_failed"], data["reference_docname"], _("No card was accepted."))
		return None
	started = helcim_client.initialize_card(
		settings.get_password("api_token"), data["currency"], data["payer_name"]
	)
	token = cast("str", started["checkoutToken"])
	frappe.cache.set_value(
		SESSION_CACHE_PREFIX + token,
		{"card_request": log.name, "secret": started["secretToken"]},
		expires_in_sec=SESSION_TTL_SECONDS,
	)
	log.db_set("output", frappe.as_json({"sessions": count}), update_modified=False)
	return token


def confirm(
	request_name: str, key: str, checkout_token: str, event_message: str | Mapping[str, object]
) -> SaveResult:
	"""Checks Helcim's signed answer for the request, then hands the caller the card's reference."""
	log, data, settings = pending(request_name, key)
	if log.status != QUEUED:
		return {"ok": False, "error": _("This link has already been used."), "return_url": data["return_url"]}
	cached: CardSession | None = cast(
		"CardSession | None", frappe.cache.get_value(SESSION_CACHE_PREFIX + checkout_token)
	)
	transaction, received_hash = unwrap_event(event_message)
	card = cast("helcim_client.Transaction", transaction)  # read after is_valid_response
	ok = (
		bool(cached)
		and cached.get("card_request") == log.name
		and helcim_client.is_valid_response(transaction, received_hash, cached["secret"])
		and str(card.get("status", "")).upper() == helcim_client.APPROVED
		and str(card.get("type", "")).lower() == helcim_client.VERIFY
		and bool(card.get("cardToken") and card.get("customerCode"))
	)
	if not ok:
		log.db_set("error", "Helcim response rejected", update_modified=False)
		return {"ok": False, "error": _("Your card wasn't accepted. Check it, or try another.")}
	frappe.cache.delete_value(SESSION_CACHE_PREFIX + checkout_token)
	saved = saved_card(settings, card)
	log.db_set(
		{"status": "Completed", "output": frappe.as_json({"card": saved["reference"]})}, update_modified=False
	)
	tell(data["on_saved"], data["reference_docname"], saved)
	return {"ok": True, "return_url": data["return_url"]}


def tell(path: str, docname: str, value: object) -> None:
	cast("Callable[[str, object], object]", frappe.get_attr(path))(docname, value)


def saved_card(settings: HelcimSettings, card: helcim_client.Transaction) -> SavedCard:
	"""The card as the caller keeps it. Its expiry comes from Helcim's record of the card, and is left empty when that
	can't be read: the card is saved either way."""
	customer_code, card_token = str(card.get("customerCode")), str(card.get("cardToken"))
	try:
		kept = helcim_client.customer_card(settings.get_password("api_token"), customer_code, card_token)
	except helcim_client.HelcimError, OSError:
		kept = None
	kind = str(card.get("cardType") or "")
	return {
		"reference": f"{customer_code}{REFERENCE_SEPARATOR}{card_token}",
		"brand": BRANDS.get(kind, kind),
		"last_four": str(card.get("cardNumber") or "")[-4:],
		"expires_on": last_day(kept.expiry) if kept else "",
	}


def last_day(expiry: str) -> str:
	"""The last day of a card's MMYY expiry, or empty for anything else."""
	if len(expiry) != len("MMYY") or not expiry.isdigit():
		return ""
	month, year = int(expiry[:2]), CENTURY + int(expiry[2:])
	if not 1 <= month <= len(calendar.month_name) - 1:
		return ""
	return date(year, month, calendar.monthrange(year, month)[1]).isoformat()


def split_reference(card_reference: str) -> tuple[str, str]:
	customer_code, _separator, card_token = card_reference.partition(REFERENCE_SEPARATOR)
	if not (customer_code and card_token):
		raise helcim_client.HelcimError("Not a Helcim card reference")
	return customer_code, card_token


def charge(
	settings: HelcimSettings,
	card_reference: str,
	amount: helcim_client.Amount,
	currency: str,
	charge_reference: str,
	description: str = "",
) -> CardCharge:
	"""Charges a saved card, unless Helcim already has a transaction under ``charge_reference``. A request Helcim won't
	accept at all (a wrong token or amount) raises. Helcim doesn't document how it words a refused card; what is read
	here (a DECLINED transaction, or an error that says declined) is part of the test-account check."""
	customer_code, card_token = split_reference(card_reference)
	token = settings.get_password("api_token")
	try:
		found = helcim_client.purchase_for_invoice(token, charge_reference)
		if found is None:
			found = helcim_client.purchase(
				token,
				helcim_client.saved_card_body(
					customer_code, card_token, amount, currency, charge_reference, description, SERVER_IP
				),
				charge_reference,
			)
	except OSError as error:
		return {"status": "unknown", "payment_reference": "", "reason": str(error)}
	except helcim_client.HelcimError as error:
		if error.is_unsettled:
			return {"status": "unknown", "payment_reference": "", "reason": str(error)}
		if error.is_refused_card:
			return {"status": "declined", "payment_reference": "", "reason": error.reason}
		raise
	state = str(found.get("status") or "").upper()
	reference = str(found.get("transactionId") or "")
	if state == helcim_client.APPROVED:
		keep_charge(reference, charge_reference)
		return {"status": "paid", "payment_reference": reference, "reason": ""}
	declined = state == helcim_client.DECLINED
	return {"status": "declined" if declined else "unknown", "payment_reference": reference, "reason": state}


def keep_charge(transaction_id: str, charge_reference: str) -> None:
	if not was_charged_here(transaction_id):
		log = create_request_log(
			{"charge_reference": charge_reference}, service_name=CHARGE_SERVICE, status="Completed"
		)
		log.db_set("request_id", transaction_id, update_modified=False)


def was_charged_here(transaction_id: str) -> bool:
	filters = {"integration_request_service": CHARGE_SERVICE, "request_id": transaction_id}
	return bool(frappe.db.exists("Integration Request", filters))


def forget(settings: HelcimSettings, card_reference: str) -> None:
	customer_code, card_token = split_reference(card_reference)
	token = settings.get_password("api_token")
	kept = helcim_client.customer_card(token, customer_code, card_token)
	if kept:
		helcim_client.delete_card(token, kept)
