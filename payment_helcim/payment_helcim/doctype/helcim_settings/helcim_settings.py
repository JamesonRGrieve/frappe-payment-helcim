# SPDX-License-Identifier: AGPL-3.0-or-later
# Gateway controller shape adapted from frappe/payments' Stripe Settings (MIT, Frappe Technologies);
# see NOTICE.
"""A Helcim account as a Frappe Payment Gateway. ERPNext's Payment Request calls
``validate_transaction_currency`` and ``get_payment_url``. The checkout page asks ``start_checkout`` for
a HelcimPay.js session, Helcim's modal takes the card, and ``confirm`` verifies the signed response
against the Payment Request's own amount before settling it."""

from collections.abc import Mapping
from typing import TYPE_CHECKING, TypedDict, Unpack, cast
from urllib.parse import urlencode

import frappe
from frappe import _
from frappe.integrations.utils import create_request_log
from frappe.model.document import Document
from frappe.utils import call_hook_method, flt, get_url, now_datetime
from payment_helcim import helcim_client

if TYPE_CHECKING:
	from erpnext.accounts.doctype.payment_request.payment_request import PaymentRequest
	from payment_helcim.cards import CardCharge, CardRequest
	from payment_helcim.holds import HoldRequest
	from payment_helcim.terminals import CardRefund, TerminalPayment, TerminalRequest

GATEWAY_PREFIX = "Helcim-"
SERVICE_NAME = "Helcim"
SUPPORTED_CURRENCIES = frozenset({"CAD", "USD"})  # Helcim processes in Canadian and US dollars
SESSION_TTL_SECONDS = 3600  # HelcimPay.js checkout tokens expire after 60 minutes
SESSION_CACHE_PREFIX = "payment_helcim:session:"


def create_payment_gateway(gateway: str, settings: str, controller: str) -> None:
	"""Register ``gateway`` as a Payment Gateway (same contract as frappe/payments' helper)."""
	if not frappe.db.exists("Payment Gateway", gateway):
		frappe.get_doc(
			{
				"doctype": "Payment Gateway",
				"gateway": gateway,
				"gateway_settings": settings,
				"gateway_controller": controller,
			}
		).insert(ignore_permissions=True)


class CheckoutSession(TypedDict):
	"""What ``start_checkout`` caches under the checkout token."""

	payment_request: str
	secret: str


def unwrap_event(
	event_message: str | Mapping[str, object],
) -> tuple[helcim_client.Transaction | None, object]:
	"""The (transaction data, hash) pair inside a HelcimPay.js SUCCESS eventMessage, which arrives as a
	JSON string or object shaped {"data": {...}, "hash": "..."}, possibly nested one level as
	{"data": {"data": {...}, "hash": "..."}}. Data that isn't an object is None, so a malformed response is
	refused like any other mismatch."""
	message: object = frappe.parse_json(event_message) if isinstance(event_message, str) else event_message
	if not isinstance(message, dict):
		return None, None
	envelope = cast("dict[str, object]", message)
	inner = envelope.get("data")
	if isinstance(inner, dict):
		nested = cast("dict[str, object]", inner)
		if "hash" in nested and isinstance(nested.get("data"), dict):
			envelope = nested
	data = envelope.get("data")
	transaction = cast("helcim_client.Transaction", data) if isinstance(data, dict) else None
	return transaction, envelope.get("hash")


class HelcimSettings(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF
		from payment_helcim.payment_helcim.doctype.helcim_terminal.helcim_terminal import HelcimTerminal

		api_token: DF.Password
		connection_status: DF.Data | None
		connection_tested_on: DF.Datetime | None
		gateway_name: DF.Data
		last_webhook_received: DF.Datetime | None
		last_webhook_type: DF.Data | None
		terminals: DF.Table[HelcimTerminal]
		webhook_verifier_token: DF.Password | None
	# end: auto-generated types

	def on_update(self) -> None:
		gateway = GATEWAY_PREFIX + self.gateway_name
		create_payment_gateway(gateway, settings="Helcim Settings", controller=self.gateway_name)
		call_hook_method("payment_gateway_enabled", gateway=gateway)

	@property
	def webhook_url(self) -> str:
		"""The address to enter in Helcim's webhook settings (a virtual field: built, never stored)."""
		return get_url(f"/api/method/payment_helcim.api.webhook?{urlencode({'gateway': self.gateway_name})}")

	@frappe.whitelist()
	def test_connection(self) -> str:
		"""Helcim's read-only connection test with this account's token; the result is kept on the record."""
		try:
			helcim_client.connection_test(self.get_password("api_token"))
			status = "Connected"
		except (helcim_client.HelcimError, OSError) as error:
			status = f"Failed: {error}"
		self.db_set(
			{"connection_status": status, "connection_tested_on": now_datetime()}, update_modified=False
		)
		return status

	def validate_transaction_currency(self, currency: str | None) -> None:
		if currency not in SUPPORTED_CURRENCIES:
			frappe.throw(_("Helcim does not support transactions in currency {0}").format(currency))

	def get_payment_url(self, **kwargs: str) -> str:
		return get_url(f"./helcim_checkout?{urlencode(kwargs)}")

	def start_checkout(self, payment_request: PaymentRequest) -> str:
		"""A HelcimPay.js checkout token for ``payment_request``'s own amount. The secret token stays
		server-side (cache, 60 min) for ``confirm``; it is never stored in the database or sent out."""
		self.validate_transaction_currency(payment_request.currency)
		currency = cast("str", payment_request.currency)  # validated above: only CAD and USD pass
		session = helcim_client.initialize(
			self.get_password("api_token"), payment_request.grand_total, currency
		)
		token = cast("str", session["checkoutToken"])
		frappe.cache.set_value(
			SESSION_CACHE_PREFIX + token,
			{"payment_request": payment_request.name, "secret": session["secretToken"]},
			expires_in_sec=SESSION_TTL_SECONDS,
		)
		create_request_log(
			{
				"payment_request": payment_request.name,
				"checkout_token": token,
				"amount": payment_request.grand_total,
				"currency": payment_request.currency,
			},
			service_name=SERVICE_NAME,
			name=None,
			status="Queued",
			reference_doctype="Payment Request",
			reference_docname=payment_request.name,
		)
		return token

	def confirm(
		self, payment_request: PaymentRequest, checkout_token: str, event_message: str | Mapping[str, object]
	) -> helcim_client.Transaction | None:
		"""Validate a HelcimPay.js SUCCESS response for ``payment_request``; returns the approved
		transaction dict, or None if anything does not match (hash, status, amount, currency)."""
		session: CheckoutSession | None = cast(
			"CheckoutSession | None", frappe.cache.get_value(SESSION_CACHE_PREFIX + checkout_token)
		)
		if not session or session["payment_request"] != payment_request.name:
			return None
		data, received_hash = unwrap_event(event_message)
		approved = cast("helcim_client.Transaction", data)  # read after is_valid_response
		ok = (
			helcim_client.is_valid_response(data, received_hash, session["secret"])
			and str(approved.get("status", "")).upper() == helcim_client.APPROVED
			and flt(approved.get("amount"), 2) == flt(payment_request.grand_total, 2)
			and str(approved.get("currency", "")).upper() == cast("str", payment_request.currency).upper()
		)
		log = frappe.get_all(
			"Integration Request",
			filters={
				"integration_request_service": SERVICE_NAME,
				"reference_docname": payment_request.name,
				"status": "Queued",
			},
			pluck="name",
			order_by="creation desc",
			limit=1,
		)
		if log:
			frappe.get_doc("Integration Request", log[0]).db_set(
				{
					"status": "Completed" if ok else "Failed",
					"output": frappe.as_json(
						{
							"transaction_id": (data or {}).get("transactionId"),
							"status": (data or {}).get("status"),
						}
					),
				},
				update_modified=False,
			)
		if not ok:
			frappe.log_error(
				title="Helcim response rejected",
				message=f"Payment Request {payment_request.name}: hash/status/amount mismatch",
			)
			return None
		frappe.cache.delete_value(SESSION_CACHE_PREFIX + checkout_token)
		return data

	# frappe-auction's hold contract (Authorize at Bid); see payment_helcim.holds.
	max_hold_days = helcim_client.HOLD_DAYS

	def get_hold_url(self, **request: Unpack[HoldRequest]) -> str:
		from payment_helcim import holds

		return holds.start(self, **request)

	def release_hold(self, hold_reference: str) -> None:
		from payment_helcim import holds

		holds.release(self, hold_reference)

	def capture_hold(self, hold_reference: str, amount: helcim_client.Amount, currency: str) -> str:
		from payment_helcim import holds

		self.validate_transaction_currency(currency)
		return holds.capture(self, hold_reference, amount)

	# The saved card contract every Zephyrex gateway implements; see payment_helcim.cards.
	def get_card_url(self, **request: Unpack[CardRequest]) -> str:
		from payment_helcim import cards

		return cards.start(self, **request)

	def charge_card(
		self,
		card_reference: str,
		amount: helcim_client.Amount,
		currency: str,
		charge_reference: str,
		description: str = "",
	) -> CardCharge:
		from payment_helcim import cards

		self.validate_transaction_currency(currency)
		return cards.charge(self, card_reference, amount, currency, charge_reference, description)

	def forget_card(self, card_reference: str) -> None:
		from payment_helcim import cards

		cards.forget(self, card_reference)

	# The card terminal contract every Zephyrex gateway implements; see payment_helcim.terminals.
	def start_terminal_payment(self, **request: Unpack[TerminalRequest]) -> TerminalPayment:
		from payment_helcim import terminals

		self.validate_transaction_currency(request["currency"])
		return terminals.start_payment(self, **request)

	def start_terminal_refund(
		self, payment_reference: str, **request: Unpack[TerminalRequest]
	) -> TerminalPayment:
		from payment_helcim import terminals

		self.validate_transaction_currency(request["currency"])
		return terminals.start_refund(self, payment_reference, **request)

	def check_terminal_payment(self, terminal_reference: str) -> TerminalPayment:
		from payment_helcim import terminals

		return terminals.check(self, terminal_reference)

	def cancel_terminal_payment(self, terminal_reference: str) -> TerminalPayment:
		from payment_helcim import terminals

		return terminals.cancel(self, terminal_reference)

	def refund_charge(
		self,
		payment_reference: str,
		amount: helcim_client.Amount,
		currency: str,
		refund_reference: str,
		reason: str = "",
	) -> CardRefund:
		from payment_helcim import terminals

		return terminals.refund_charge(self, payment_reference, amount, currency, refund_reference, reason)

	def refund(
		self, transaction_id: int | str, amount: helcim_client.Amount, ip_address: str
	) -> helcim_client.Json:
		return helcim_client.refund(self.get_password("api_token"), transaction_id, amount, ip_address)
