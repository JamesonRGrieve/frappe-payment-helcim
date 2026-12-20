# SPDX-License-Identifier: AGPL-3.0-or-later
"""Taking a card at the till: the amount beside a terminal's mode of payment on a draft POS Invoice or Sales Invoice
(Include Payment) goes to that terminal, and the row gets the payment's reference once it is approved. On a return,
the same row's negative amount is refunded on the terminal.

Each request is an Integration Request of the invoice, kept before the gateway is asked, so a closed browser, a lost
answer or a second click finds the same request again instead of charging twice. Its name is the gateway's
``charge_reference``. An invoice can't be submitted, or deleted, while a terminal holds money it doesn't show.

This module is the same in every Zephyrex gateway app but for the names at the top: each gateway works alone."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, NotRequired, TypedDict, cast

import frappe
from frappe import _
from frappe.integrations.utils import create_request_log
from frappe.utils import flt, fmt_money
from payment_helcim.helcim_client import HelcimError as GatewayError

if TYPE_CHECKING:
	# ERPNext's POSInvoice is a SalesInvoice too.
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice as Invoice
	from erpnext.accounts.doctype.sales_invoice_payment.sales_invoice_payment import SalesInvoicePayment
	from frappe.integrations.doctype.integration_request.integration_request import IntegrationRequest
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import (
		HelcimSettings as Settings,
	)
	from payment_helcim.terminals import TerminalPayment

SETTINGS, TERMINAL, SERVICE_NAME = "Helcim Settings", "Helcim Terminal", "Helcim Terminal"

REQUEST = "Integration Request"
INVOICES = ("POS Invoice", "Sales Invoice")
# An Integration Request's status for each way a terminal request stands.
WAITING, PAID = "Queued", "Completed"
STATUS = {
	"waiting": WAITING,
	"unknown": WAITING,
	"paid": PAID,
	"declined": "Failed",
	"cancelled": "Cancelled",
}


class Terminal(TypedDict):
	"""A terminal row of the gateway's settings."""

	name: str
	parent: str
	terminal_name: str
	device: str
	mode_of_payment: str
	pos_profile: str | None


class Sent(TypedDict):
	"""What was sent, as the Integration Request's data keeps it. ``refund_of`` names the request it gives back."""

	gateway_settings: str
	terminal: str
	terminal_name: str
	mode_of_payment: str
	row: str
	amount: float
	currency: str
	refund_of: str
	payment_reference: str


class Choice(TypedDict):
	name: str
	label: str


class TillAnswer(TypedDict):
	"""What the till shows: several terminals to choose from, or how the request stands. Once it is ``paid``, ``row``,
	``amount`` (negative for a refund) and ``reference_no`` go on the invoice."""

	status: Literal["choose", "waiting", "paid", "declined", "cancelled", "unknown"]
	choices: NotRequired[list[Choice]]
	request: NotRequired[str]
	terminal_name: NotRequired[str]
	row: NotRequired[str]
	mode_of_payment: NotRequired[str]
	amount: NotRequired[float]
	currency: NotRequired[str]
	reference_no: NotRequired[str]
	reason: NotRequired[str]


@dataclass
class Request:
	"""One terminal request of an invoice."""

	log: IntegrationRequest
	sent: Sent
	outcome: TerminalPayment | None

	@classmethod
	def load(cls, name: str) -> Request:
		log: IntegrationRequest = frappe.get_doc(REQUEST, name, for_update=True)
		return cls(
			log,
			cast("Sent", frappe.parse_json(log.data)),
			cast("TerminalPayment | None", frappe.parse_json(log.output or "{}") or None),
		)

	@property
	def settings(self) -> Settings:
		return cast("Settings", frappe.get_doc(SETTINGS, self.sent["gateway_settings"]))

	@property
	def reference(self) -> str:
		return self.outcome["payment_reference"] if self.outcome else ""

	@property
	def taken(self) -> float:
		"""What the terminal took, or gave back (negative)."""
		amount = flt(self.outcome["amount"]) if self.outcome else 0.0
		return -amount if self.sent["refund_of"] else amount

	def answer(self) -> TillAnswer:
		return {
			"status": self.outcome["status"] if self.outcome else "unknown",
			"request": str(self.log.name),
			"terminal_name": self.sent["terminal_name"],
			"row": self.sent["row"],
			"mode_of_payment": self.sent["mode_of_payment"],
			"amount": self.taken or self.sent["amount"],
			"currency": self.sent["currency"],
			"reference_no": self.reference,
			"reason": self.outcome["reason"] if self.outcome else "",
		}


def requests(doctype: str, name: str, *statuses: str) -> list[Request]:
	names = frappe.get_all(
		REQUEST,
		filters={
			"integration_request_service": SERVICE_NAME,
			"reference_doctype": doctype,
			"reference_docname": name,
			"status": ["in", statuses],
		},
		order_by="creation asc",
		pluck="name",
	)
	return [Request.load(found) for found in names]


def kept(doctype: str, name: str) -> list[Request]:
	"""The invoice's paid requests that weren't given back on the same invoice."""
	paid = requests(doctype, name, PAID)
	returned = {request.sent["refund_of"] for request in paid}
	here = {str(request.log.name) for request in paid}
	return [
		request
		for request in paid
		if str(request.log.name) not in returned and request.sent["refund_of"] not in here
	]


def unshown(doc: Invoice) -> Iterator[Request]:
	"""Money a terminal took or gave back that isn't on the invoice's payment rows."""
	shown = {(row.reference_no, flt(row.amount, 2)) for row in doc.payments}
	for request in kept(doc.doctype, str(doc.name)):
		if (request.reference, flt(request.taken, 2)) not in shown:
			yield request


def terminals(doc: Invoice) -> list[Terminal]:
	"""The terminals the invoice's till can use for its modes of payment."""
	rows = cast(
		"list[Terminal]",
		frappe.get_all(
			TERMINAL,
			filters={
				"parenttype": SETTINGS,
				"mode_of_payment": ["in", [row.mode_of_payment for row in doc.payments] or [""]],
			},
			fields=["name", "parent", "terminal_name", "device", "mode_of_payment", "pos_profile"],
			order_by="parent asc, idx asc",
		),
	)
	return [row for row in rows if not row["pos_profile"] or row["pos_profile"] == doc.pos_profile]


def draft(doctype: str, name: str) -> Invoice:
	"""The draft invoice, locked, for a cashier who may change it."""
	if doctype not in INVOICES:
		raise frappe.PermissionError
	doc: Invoice = cast("Invoice", frappe.get_doc(doctype, name, for_update=True))
	doc.check_permission("write")
	if doc.docstatus != 0:
		frappe.throw(_("{0} is already submitted.").format(name))
	return doc


@frappe.whitelist()
def offered(doctype: str, name: str) -> bool:
	"""Whether a terminal can take any of the invoice's modes of payment."""
	if doctype not in INVOICES:
		return False
	doc: Invoice = cast("Invoice", frappe.get_doc(doctype, name))
	doc.check_permission("read")
	return bool(terminals(doc))


@frappe.whitelist(methods=["POST"])
def send(doctype: str, name: str, terminal: str = "") -> TillAnswer:
	"""Sends the first amount a terminal hasn't approved yet to the terminal, or picks up the request that is already
	there. The amount is the saved invoice's own, never the browser's."""
	doc = draft(doctype, name)
	for waiting in requests(doctype, name, WAITING):
		return follow(waiting)
	for request in unshown(doc):
		return request.answer()
	offers = terminals(doc)
	row = unapproved(doc, {offer["mode_of_payment"] for offer in offers})
	if row is None:
		frappe.throw(_("Enter the amount to take on the card terminal first."))
	matching = [offer for offer in offers if offer["mode_of_payment"] == row.mode_of_payment]
	chosen = [offer for offer in matching if offer["name"] == terminal] if terminal else matching
	if len(chosen) != 1:
		return {
			"status": "choose",
			"choices": [{"name": offer["name"], "label": offer["terminal_name"]} for offer in matching],
		}
	return ask(doc, row, chosen[0])


def unapproved(doc: Invoice, modes: set[str]) -> SalesInvoicePayment | None:
	return next(
		(
			row
			for row in doc.payments
			if row.mode_of_payment in modes and flt(row.amount) and not row.reference_no
		),
		None,
	)


def ask(doc: Invoice, row: SalesInvoicePayment, terminal: Terminal) -> TillAnswer:
	amount = flt(row.amount, 2)
	paid = original(doc, row.mode_of_payment, -amount) if amount < 0 else None
	return begin(
		doc,
		{
			"gateway_settings": terminal["parent"],
			"terminal": terminal["device"],
			"terminal_name": terminal["terminal_name"],
			"mode_of_payment": row.mode_of_payment,
			"row": str(row.name),
			"amount": amount,
			"currency": str(doc.currency),
			"refund_of": str(paid.log.name) if paid else "",
			"payment_reference": paid.reference if paid else "",
		},
	)


def original(doc: Invoice, mode_of_payment: str, amount: float) -> Request:
	"""The terminal payment a return gives back: one of the returned invoice's, of at least the amount."""
	against = str(doc.return_against or "")
	for request in kept(doc.doctype, against) if against else []:
		if request.sent["mode_of_payment"] == mode_of_payment and flt(request.taken, 2) >= amount:
			return request
	frappe.throw(
		_("No terminal payment of {0} was found to refund.").format(fmt_money(amount, currency=doc.currency))
	)


def begin(doc: Invoice, sent: Sent) -> TillAnswer:
	"""Keeps the request, then sends it. Committed in between, so whatever happens next the request is known."""
	log = create_request_log(
		sent, service_name=SERVICE_NAME, reference_doctype=doc.doctype, reference_docname=str(doc.name)
	)
	frappe.db.commit()
	return start(Request.load(str(log.name)))


def start(request: Request) -> TillAnswer:
	"""Starts the request at the gateway. Starting one again only tells how it stands."""
	sent, settings = request.sent, request.settings
	name = str(request.log.name)
	description = str(request.log.reference_docname)
	amount = abs(sent["amount"])
	if sent["refund_of"]:
		return conclude(
			request,
			lambda: settings.start_terminal_refund(
				sent["payment_reference"],
				terminal=sent["terminal"],
				amount=amount,
				currency=sent["currency"],
				charge_reference=name,
				description=description,
			),
		)
	return conclude(
		request,
		lambda: settings.start_terminal_payment(
			terminal=sent["terminal"],
			amount=amount,
			currency=sent["currency"],
			charge_reference=name,
			description=description,
		),
	)


def conclude(request: Request, call: Callable[[], TerminalPayment]) -> TillAnswer:
	"""Records how the gateway says the request stands. One it refuses at the first try has failed. A refusal after that
	says nothing about the money, so the request keeps waiting."""
	log = request.log
	try:
		request.outcome = call()
	except GatewayError as error:
		first = request.outcome is None
		detail = {"error": str(error), "detail": getattr(error, "detail", None)}
		log.db_set(
			{"status": "Failed" if first else WAITING, "error": frappe.as_json(detail)}, update_modified=False
		)
		frappe.db.commit()
		reason = _(
			"The terminal didn't accept the request. Check that it is on, connected and paired. ({0})"
		).format(error.reason or str(error))
		return {"status": "declined" if first else "unknown", "request": str(log.name), "reason": reason}
	status = STATUS[request.outcome["status"]]
	log.db_set({"status": status, "output": frappe.as_json(request.outcome)}, update_modified=False)
	if status == PAID:
		note(request)
	frappe.db.commit()
	return request.answer()


def note(request: Request) -> None:
	"""Puts the reference on the saved row, for a browser that closed before it could. A payment given back on the same
	invoice takes it off again."""
	row = ("Sales Invoice Payment", request.sent["row"])
	here = {"name": request.sent["refund_of"], "reference_docname": request.log.reference_docname}
	given_back = bool(request.sent["refund_of"]) and bool(frappe.db.exists(REQUEST, here))
	if frappe.db.exists(*row):
		frappe.db.set_value(*row, "reference_no", None if given_back else request.reference)


def follow(request: Request) -> TillAnswer:
	"""How a waiting request stands now. One the gateway never confirmed is started again, which never charges twice."""
	if not (request.outcome and request.outcome["terminal_reference"]):
		return start(request)
	reference = request.outcome["terminal_reference"]
	return conclude(request, lambda: request.settings.check_terminal_payment(reference))


def opened(name: str) -> Request:
	"""A terminal request, for a cashier who may change its invoice."""
	if not frappe.db.exists(REQUEST, {"name": name, "integration_request_service": SERVICE_NAME}):
		raise frappe.DoesNotExistError
	request = Request.load(name)
	frappe.has_permission(
		str(request.log.reference_doctype), "write", str(request.log.reference_docname), throw=True
	)
	return request


@frappe.whitelist(methods=["POST"])
def watch(request: str) -> TillAnswer:
	"""How the request stands; the till asks every few seconds while the customer is at the terminal."""
	found = opened(request)
	return follow(found) if found.log.status == WAITING else found.answer()


@frappe.whitelist(methods=["POST"])
def stop(request: str) -> TillAnswer:
	"""Cancels the request. The customer may have paid first, so the answer can still be ``paid``."""
	found = opened(request)
	if found.log.status != WAITING:
		return found.answer()
	if not (found.outcome and found.outcome["terminal_reference"]):
		# Never confirmed: only a started request has something to cancel.
		start(found)
	if found.log.status != WAITING or not (found.outcome and found.outcome["terminal_reference"]):
		return found.answer()
	reference = found.outcome["terminal_reference"]
	return conclude(found, lambda: found.settings.cancel_terminal_payment(reference))


@frappe.whitelist(methods=["POST"])
def give_back(doctype: str, name: str) -> TillAnswer:
	"""Refunds a terminal payment of an invoice that won't go ahead, on the terminal that took it."""
	doc = draft(doctype, name)
	for waiting in requests(doctype, name, WAITING):
		return follow(waiting)
	for paid in kept(doctype, name):
		if paid.sent["refund_of"]:
			continue
		return begin(
			doc,
			{
				**paid.sent,
				"amount": -paid.taken,
				"refund_of": str(paid.log.name),
				"payment_reference": paid.reference,
			},
		)
	frappe.throw(_("No terminal payment is left to refund on this invoice."))


def check_invoice(doc: Invoice, method: str | None = None) -> None:
	"""Before submit: nothing is still on a terminal, everything a terminal took is on the invoice, and at a till with
	its own terminal every amount in that terminal's mode of payment was approved there. The Sales Invoice that POS
	closing consolidates is made of invoices already checked."""
	del method
	if doc.get("is_consolidated"):
		return
	settled(doc)
	modes = {row["mode_of_payment"] for row in terminals(doc) if row["pos_profile"]}
	approved = {request.reference for request in kept(doc.doctype, str(doc.name))}
	for row in doc.payments:
		if row.mode_of_payment in modes and flt(row.amount) and row.reference_no not in approved:
			frappe.throw(
				_("{0} of {1} hasn't been approved on the card terminal.").format(
					_(row.mode_of_payment), fmt_money(row.amount, currency=doc.currency)
				)
			)


def settled(doc: Invoice) -> None:
	if requests(doc.doctype, str(doc.name), WAITING):
		frappe.throw(_("The card terminal is still waiting for the customer. Finish or cancel that first."))
	for request in unshown(doc):
		frappe.throw(
			_("The card terminal shows {0} that isn't on this invoice.").format(
				fmt_money(request.taken, currency=request.sent["currency"])
			)
		)


def check_deletion(doc: Invoice, method: str | None = None) -> None:
	"""Before a draft is deleted: no terminal holds money for it."""
	del method
	name = str(doc.name)
	if doc.docstatus == 0 and (requests(doc.doctype, name, WAITING) or kept(doc.doctype, name)):
		frappe.throw(_("A card terminal took a payment for this invoice. Cancel or refund it first."))
