# SPDX-License-Identifier: AGPL-3.0-or-later
"""Whitelisted endpoints: the checkout page's session start + confirmation, Helcim's webhook, and a
manager-only refund. Settling follows frappe/payments (MIT; see NOTICE): run the reference's
``on_payment_authorized`` hook; ERPNext's own Payment Request has none and the webshop's skips
guests (e.g. a customer paying an emailed invoice link), so an unpaid request is recorded here."""

import json
from typing import TYPE_CHECKING, cast

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import now_datetime
from payment_helcim import cards, helcim_client, terminals
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import GATEWAY_PREFIX, SERVICE_NAME

if TYPE_CHECKING:
	from typing import Protocol

	from erpnext.accounts.doctype.payment_request.payment_request import PaymentRequest
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

	class LogRow(Protocol):
		reference_docname: str
		output: str | None

	class RefundLogRow(Protocol):
		name: str
		output: str | None


PAYABLE_STATUSES = ("Requested", "Initiated", "Partially Paid")
SUCCESS_PAGE = "payment-success"
FAILED_PAGE = "payment-failed"
# Per visitor address: the card page is not for testing stolen cards.
CARD_SAVES_PER_HOUR = 20


def payable_request(name: str) -> tuple[PaymentRequest, HelcimSettings]:
	"""The submitted, unpaid Payment Request ``name`` and its Helcim Settings, or a 404/validation error."""
	if not frappe.db.exists("Payment Request", name):
		raise frappe.DoesNotExistError
	request: PaymentRequest = frappe.get_doc("Payment Request", name)
	gateway = request.payment_gateway or ""
	if request.docstatus != 1 or not gateway.startswith(GATEWAY_PREFIX):
		frappe.throw(_("This payment request cannot be paid with Helcim."))
	if request.status not in PAYABLE_STATUSES:
		frappe.throw(_("This payment request is already {0}.").format(_(request.status)))
	controller = str(frappe.db.get_value("Payment Gateway", gateway, "gateway_controller"))
	return request, cast("HelcimSettings", frappe.get_doc("Helcim Settings", controller))


def settle(request: PaymentRequest) -> str | None:
	"""Mark ``request`` paid after an approved Helcim transaction; returns where to send the payer."""
	redirect_to = cast("str | None", request.run_method("on_payment_authorized", "Completed"))
	request.reload()
	if request.status != "Paid":
		user = frappe.session.user
		try:
			frappe.set_user("Administrator")  # a guest paying an emailed link may not create a Payment Entry
			request.set_as_paid()
		finally:
			frappe.set_user(user)
	return redirect_to


@frappe.whitelist(allow_guest=True, methods=["POST"])
def start_checkout(payment_request: str) -> dict[str, str]:
	"""A HelcimPay.js checkout token for Payment Request ``payment_request``."""
	request, settings = payable_request(payment_request)
	token = ""
	try:
		token = settings.start_checkout(request)
	except helcim_client.HelcimError, OSError:
		frappe.log_error(title="Helcim checkout initialisation failed", message=frappe.get_traceback())
		frappe.throw(_("Card payments are unavailable right now. Please try again later."))
	frappe.db.commit()
	return {"checkout_token": token}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def confirm_payment(payment_request: str, checkout_token: str, event_message: str) -> dict[str, str]:
	"""Verify the modal's SUCCESS response and settle ``payment_request``."""
	request, settings = payable_request(payment_request)
	if not settings.confirm(request, checkout_token, event_message):
		frappe.db.commit()  # keep the failed Integration Request for the audit trail
		return {"redirect_to": FAILED_PAGE}
	redirect_to = settle(request)
	frappe.db.commit()
	return {"redirect_to": redirect_to or f"{SUCCESS_PAGE}?doctype=Payment%20Request&docname={request.name}"}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def webhook(gateway: str) -> dict[str, bool]:
	"""Helcim webhook (``?gateway=<gateway name>``), signature-checked. A ``cardTransaction`` event is
	matched to the Payment Request whose checkout recorded that transaction id; an unmatched one is
	logged for manual reconciliation rather than guessed at."""
	settings = cast("HelcimSettings", frappe.get_doc("Helcim Settings", gateway))
	raw = frappe.request.get_data(as_text=True)
	if not helcim_client.is_valid_webhook(
		settings.get_password("webhook_verifier_token", raise_exception=False),
		frappe.get_request_header("webhook-id"),
		frappe.get_request_header("webhook-timestamp"),
		raw,
		frappe.get_request_header("webhook-signature"),
	):
		raise frappe.PermissionError
	event = cast("dict[str, object]", json.loads(raw))
	frappe.db.set_value(
		"Helcim Settings",
		str(settings.name),
		{"last_webhook_received": now_datetime(), "last_webhook_type": str(event.get("type") or "")},
		update_modified=False,
	)
	if event.get("type") == "terminalCancel":
		terminals.keep_cancellation(cast("dict[str, object]", event.get("data") or {}))
	if event.get("type") != "cardTransaction" or not event.get("id"):
		return {"ok": True}
	transaction_id = str(event["id"])
	if cards.was_charged_here(transaction_id):
		return {"ok": True}
	logs: list[LogRow] = cast(
		"list[LogRow]",
		frappe.get_all(
			"Integration Request",
			filters={"integration_request_service": SERVICE_NAME, "status": "Completed"},
			fields=["reference_docname", "output"],
			order_by="creation desc",
			limit=200,
		),
	)
	for log in logs:
		if str(json.loads(log.output or "{}").get("transaction_id")) == transaction_id:
			if frappe.db.get_value("Payment Request", log.reference_docname, "status") in PAYABLE_STATUSES:
				settle(frappe.get_doc("Payment Request", log.reference_docname))
				frappe.db.commit()
			return {"ok": True}
	if terminals.was_sent_here(settings, transaction_id):
		return {"ok": True}
	frappe.log_error(
		title="Unmatched Helcim transaction",
		message=f"Helcim card transaction {transaction_id} has no confirmed checkout here",
	)
	return {"ok": True}


@frappe.whitelist(methods=["POST"])
def refund(payment_request: str) -> dict[str, object]:
	"""Refund the Helcim transaction that paid ``payment_request`` in full (Accounts Manager only). Helcim
	refunds need the transaction's batch closed (same-day: reverse in the Helcim dashboard). The
	accounting reversal (a return Payment Entry) stays a deliberate manual step in ERPNext."""
	frappe.only_for(("Accounts Manager", "System Manager"))
	request = frappe.get_doc("Payment Request", payment_request)
	log: list[RefundLogRow] = cast(
		"list[RefundLogRow]",
		frappe.get_all(
			"Integration Request",
			filters={
				"reference_doctype": "Payment Request",
				"reference_docname": request.name,
				"integration_request_service": SERVICE_NAME,
				"status": "Completed",
			},
			fields=["name", "output"],
			order_by="creation desc",
			limit=1,
		),
	)
	transaction_id = json.loads(log[0].output or "{}").get("transaction_id") if log else None
	if not transaction_id:
		frappe.throw(_("No completed Helcim transaction found for {0}.").format(request.name))
	controller = cast(
		"str", frappe.db.get_value("Payment Gateway", request.payment_gateway, "gateway_controller")
	)
	result = cast("HelcimSettings", frappe.get_doc("Helcim Settings", controller)).refund(
		transaction_id, request.grand_total, frappe.local.request_ip or "127.0.0.1"
	)
	frappe.get_doc("Integration Request", log[0].name).add_comment(
		"Info", f"Refund transaction {result.get('transactionId')}: {result.get('status')}"
	)
	return {"refund_transaction_id": result.get("transactionId"), "status": result.get("status")}


@frappe.whitelist(methods=["POST"])
def start_hold(request: str) -> dict[str, str]:
	"""A HelcimPay.js preauthorisation checkout token for frappe-auction hold request ``request``."""
	from payment_helcim import holds

	token = ""
	try:
		token = holds.session(request, frappe.session.user)
	except helcim_client.HelcimError, OSError:
		frappe.log_error(title="Helcim hold initialisation failed", message=frappe.get_traceback())
		frappe.throw(_("Card authorisation is unavailable right now. Please try again later."))
	return {"checkout_token": token}


@frappe.whitelist(methods=["POST"])
def confirm_hold(request: str, checkout_token: str, event_message: str) -> dict[str, object]:
	"""Verify the modal's SUCCESS response for hold request ``request`` and tell the auction."""
	from payment_helcim import holds

	return holds.confirm(request, checkout_token, event_message, frappe.session.user)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=CARD_SAVES_PER_HOUR, seconds=60 * 60)
def start_card(request: str, key: str) -> dict[str, str | None]:
	"""A HelcimPay.js token to save a card for the link ``request`` with its ``key``; null once the link has ended."""
	token = None
	try:
		token = cards.session(request, key)
	except helcim_client.HelcimError, OSError:
		frappe.log_error(title="Helcim card session failed", message=frappe.get_traceback())
		frappe.throw(_("Cards can't be saved right now. Please try again later."))
	return {"checkout_token": token}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=CARD_SAVES_PER_HOUR, seconds=60 * 60)
def confirm_card(request: str, key: str, checkout_token: str, event_message: str) -> cards.SaveResult:
	"""Check the window's SUCCESS answer and keep the card for whoever asked."""
	return cards.confirm(request, key, checkout_token, event_message)
