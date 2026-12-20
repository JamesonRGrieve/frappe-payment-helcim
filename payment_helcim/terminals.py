# SPDX-License-Identifier: AGPL-3.0-or-later
"""Card terminals: an amount is sent to a Helcim Smart Terminal, the customer pays or is refunded there, and the caller
asks how it ended.

The contract every Zephyrex gateway implements on its settings (``start_terminal_payment``, ``start_terminal_refund``,
``check_terminal_payment``, ``cancel_terminal_payment``, ``refund_charge``):

- Starting answers at once, usually ``waiting`` with a ``terminal_reference`` to check or cancel. A request is known by
  its ``charge_reference`` and never runs twice: after ``unknown`` the caller starts it again with the same one and
  learns how it stands. Another try at the same sale needs a new one.
- ``paid`` carries the amount that was really taken (or given back) and the ``payment_reference`` a refund needs.
  ``cancelled`` and ``declined`` took nothing.
- Cancelling asks the terminal to stop. The customer may have paid by then, so the answer can still be ``paid``.
- ``refund_charge`` refunds a payment without its card, whether it was taken online, on a saved card or on a terminal.
- A request the gateway won't accept at all (a wrong token, an unpaired terminal) raises.

Helcim only accepts a request; how it ended is read from its list of card transactions. A purchase is found by the
invoice number it was given. A refund takes no number of ours, so it is found as a new refund of the same card and
amount. Helcim can't cancel from here: the customer or cashier does it on the terminal, which the webhook reports. A
request the terminal has had for ``GIVE_UP_SECONDS`` without a transaction can be given up."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Literal, NamedTuple, TypedDict, Unpack, cast

import frappe
from frappe import _
from frappe.utils import add_days, today
from payment_helcim import helcim_client
from payment_helcim.cards import BRANDS, SERVER_IP

if TYPE_CHECKING:
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

PURCHASE, REFUND = "purchase", "refund"
REFERENCE_SEPARATOR = "|"
# A debit card is refunded only in the customer's hand. Helcim names Interac both ways.
DEBIT = ("DB", "IN")
GIVE_UP_SECONDS = 600
KEPT_SECONDS = 24 * 60 * 60
BAD_REQUEST = 400
CACHE_PREFIX = "payment_helcim:terminal:"


class TerminalRequest(TypedDict):
	"""What a start takes, by keyword. ``terminal`` is the gateway's own id of the device."""

	terminal: str
	amount: helcim_client.Amount
	currency: str
	charge_reference: str
	description: str


class TerminalPayment(TypedDict):
	"""How a terminal request stands."""

	status: Literal["waiting", "paid", "declined", "cancelled", "unknown"]
	terminal_reference: str
	payment_reference: str
	amount: str
	brand: str
	last_four: str
	reason: str


class CardRefund(TypedDict):
	"""How a refund ended. After ``unknown``, ask again with the same ``refund_reference``."""

	status: Literal["refunded", "declined", "unknown"]
	refund_reference: str
	reason: str


class Asked(NamedTuple):
	"""What a ``terminal_reference`` says: the kind of request, our number for it, its device, when it was sent
	(seconds), and for a refund the card, the amount and the newest transaction before it."""

	kind: str
	number: str
	device: str
	sent_at: int
	card: str = ""
	amount: str = ""
	after: int = 0

	@property
	def reference(self) -> str:
		return REFERENCE_SEPARATOR.join(str(part) for part in self)

	@classmethod
	def parse(cls, reference: str) -> Asked:
		try:
			kind, number, device, sent_at, card, amount, after = reference.split(REFERENCE_SEPARATOR)
			return cls(kind, number, device, int(sent_at), card, amount, int(after))
		except ValueError as error:
			raise helcim_client.HelcimError("Not a Helcim terminal reference") from error


def answer(
	status: Literal["waiting", "paid", "declined", "cancelled", "unknown"],
	terminal_reference: str = "",
	reason: str = "",
) -> TerminalPayment:
	return {
		"status": status,
		"terminal_reference": terminal_reference,
		"payment_reference": "",
		"amount": "0",
		"brand": "",
		"last_four": "",
		"reason": reason,
	}


def start_payment(settings: HelcimSettings, **request: Unpack[TerminalRequest]) -> TerminalPayment:
	asked = Asked(PURCHASE, request["charge_reference"], request["terminal"], int(time.time()))
	body: helcim_client.Json = {
		"currency": request["currency"].upper(),
		"transactionAmount": helcim_client.money(request["amount"]),
		"invoiceNumber": request["charge_reference"],
	}
	return send(settings, asked, body)


def start_refund(
	settings: HelcimSettings, payment_reference: str, **request: Unpack[TerminalRequest]
) -> TerminalPayment:
	"""A debit payment is refunded on the terminal. Helcim refunds a credit card without it, so that one is ``paid`` at
	once."""
	token = str(settings.get_password("api_token"))
	try:
		original = helcim_client.card_transaction(token, payment_reference)
		if original.get("cardType") not in DEBIT:
			return without_card(settings, payment_reference, request)
		recent = recent_transactions(token)
	except OSError as error:
		return answer("unknown", reason=str(error))
	except helcim_client.HelcimError as error:
		if error.is_unsettled:
			return answer("unknown", reason=str(error))
		raise
	amount = helcim_client.money(request["amount"])
	asked = Asked(
		REFUND,
		request["charge_reference"],
		request["terminal"],
		int(time.time()),
		str(original.get("cardNumber") or ""),
		str(amount),
		newest(recent, payment_reference),
	)
	return send(
		settings, asked, {"transactionAmount": amount, "originalTransactionId": int(payment_reference)}
	)


def without_card(
	settings: HelcimSettings, payment_reference: str, request: TerminalRequest
) -> TerminalPayment:
	amount, currency = request["amount"], request["currency"]
	refund = refund_charge(settings, payment_reference, amount, currency, request["charge_reference"])
	if refund["status"] != "refunded":
		return answer(refund["status"], reason=refund["reason"])
	return {**answer("paid"), "payment_reference": refund["refund_reference"], "amount": str(amount)}


def send(settings: HelcimSettings, asked: Asked, body: helcim_client.Json) -> TerminalPayment:
	"""Puts the request on the terminal, once: what was sent under its number is remembered first, so the same number
	again is only looked up. A terminal that refuses forgets it."""
	key = f"{CACHE_PREFIX}sent:{asked.number}"
	before = cast("str | None", frappe.cache.get_value(key))
	if before:
		return check(settings, before)
	frappe.cache.set_value(key, asked.reference, expires_in_sec=KEPT_SECONDS)
	if asked.kind == REFUND:
		expect_refund(asked.card)
	try:
		helcim_client.start_on_device(str(settings.get_password("api_token")), asked.device, asked.kind, body)
	except OSError as error:
		return answer("unknown", asked.reference, str(error))
	except helcim_client.HelcimError as error:
		# A device that isn't listening (409) took nothing, unlike a conflict elsewhere at Helcim.
		if error.is_unsettled and error.status != helcim_client.CONFLICT:
			return answer("unknown", asked.reference, str(error))
		frappe.cache.delete_value(key)
		raise
	return answer("waiting", asked.reference)


def check(settings: HelcimSettings, terminal_reference: str) -> TerminalPayment:
	asked = Asked.parse(terminal_reference)
	token = str(settings.get_password("api_token"))
	try:
		if asked.kind == PURCHASE:
			found = helcim_client.purchase_for_invoice(token, asked.number)
		else:
			found = made_since(recent_transactions(token), asked.card, float(asked.amount), asked.after)
	except OSError as error:
		return answer("unknown", terminal_reference, str(error))
	except helcim_client.HelcimError as error:
		if error.is_unsettled:
			return answer("unknown", terminal_reference, str(error))
		raise
	if found:
		return transaction_state(found, terminal_reference)
	return answer("cancelled" if was_cancelled(asked) else "waiting", terminal_reference)


def transaction_state(found: helcim_client.Json, terminal_reference: str) -> TerminalPayment:
	state = str(found.get("status") or "").upper()
	if state != helcim_client.APPROVED:
		return answer("declined", terminal_reference, state)
	kind = str(found.get("cardType") or "")
	return {
		**answer("paid", terminal_reference),
		"payment_reference": str(found["transactionId"]),
		"amount": str(abs(cast("float", found["amount"]))),
		"brand": "Interac" if kind in DEBIT else BRANDS.get(kind, kind),
		"last_four": str(found.get("cardNumber") or "")[-4:],
	}


def cancel(settings: HelcimSettings, terminal_reference: str) -> TerminalPayment:
	state = check(settings, terminal_reference)
	if state["status"] != "waiting":
		return state
	asked = Asked.parse(terminal_reference)
	if time.time() - asked.sent_at > GIVE_UP_SECONDS:
		# Forgotten here, so if it is paid after all the webhook reports a transaction nobody expected.
		frappe.cache.delete_value(f"{CACHE_PREFIX}sent:{asked.number}")
		return answer("cancelled", terminal_reference, "No transaction")
	return {**state, "reason": _("Press cancel on the terminal itself. Helcim can't cancel it from here.")}


def recent_transactions(token: str) -> list[helcim_client.Json]:
	"""Since yesterday, as Helcim keeps Mountain Time."""
	return helcim_client.transactions_since(token, str(add_days(today(), -1)))


def newest(transactions: list[helcim_client.Json], at_least: str) -> int:
	return max([int(at_least), *(cast("int", item["transactionId"]) for item in transactions)])


def made_since(
	transactions: list[helcim_client.Json], card: str, amount: float, after: int
) -> helcim_client.Json | None:
	"""A refund of this card and amount newer than transaction ``after``, an approved one before a declined one."""
	found = [
		item
		for item in transactions
		if item.get("type") == REFUND
		and cast("int", item["transactionId"]) > after
		and item.get("cardNumber") == card
		and abs(cast("float", item["amount"])) == amount
	]
	return next(
		(item for item in found if item.get("status") == helcim_client.APPROVED), found[0] if found else None
	)


def keep_cancellation(data: dict[str, object]) -> None:
	"""The webhook's ``terminalCancel``: a purchase's names its invoice number, a refund's only the device."""
	name = str(data.get("invoiceNumber") or data.get("deviceCode") or "")
	frappe.cache.set_value(f"{CACHE_PREFIX}cancelled:{name}", time.time(), expires_in_sec=KEPT_SECONDS)


def was_cancelled(asked: Asked) -> bool:
	name = asked.number if asked.kind == PURCHASE else asked.device
	at = cast("float | None", frappe.cache.get_value(f"{CACHE_PREFIX}cancelled:{name}"))
	return bool(at) and cast("float", at) >= asked.sent_at


def expect_refund(card: str) -> None:
	frappe.cache.set_value(f"{CACHE_PREFIX}refunding:{card}", time.time(), expires_in_sec=KEPT_SECONDS)


def was_sent_here(settings: HelcimSettings, transaction_id: str) -> bool:
	"""Whether a transaction the webhook names came from a terminal request or refund of this site, or took nothing."""
	try:
		found = helcim_client.card_transaction(str(settings.get_password("api_token")), transaction_id)
	except helcim_client.HelcimError, OSError:
		return False
	if found.get("status") == helcim_client.DECLINED:
		return True
	if found.get("type") == REFUND:
		return frappe.cache.get_value(f"{CACHE_PREFIX}refunding:{found.get('cardNumber')}") is not None
	return frappe.cache.get_value(f"{CACHE_PREFIX}sent:{found.get('invoiceNumber')}") is not None


def refund_charge(
	settings: HelcimSettings,
	payment_reference: str,
	amount: helcim_client.Amount,
	currency: str,
	refund_reference: str,
	reason: str = "",
) -> CardRefund:
	"""Helcim refunds only from a closed batch, so a payment of the same day is reversed instead, whole. Helcim keeps an
	idempotency key five minutes: asked again later, the refund is looked for before it is tried again."""
	del currency, reason  # Helcim takes neither: it refunds in the payment's own currency.
	token = str(settings.get_password("api_token"))
	value = helcim_client.money(amount)
	key = f"{CACHE_PREFIX}refund:{refund_reference}"
	try:
		original = helcim_client.card_transaction(token, payment_reference)
		card = str(original.get("cardNumber") or "")
		expect_refund(card)
		recent = recent_transactions(token)
		after = cast("int | None", frappe.cache.get_value(key))
		made = made_since(recent, card, value, after) if after else None
		if not after:
			frappe.cache.set_value(key, newest(recent, payment_reference), expires_in_sec=KEPT_SECONDS)
		if made is None:
			whole = cast("float", original["amount"]) == value
			made = refund_or_reverse(token, payment_reference, value, refund_reference, whole=whole)
	except OSError as error:
		return {"status": "unknown", "refund_reference": "", "reason": str(error)}
	except helcim_client.HelcimError as error:
		if error.is_unsettled:
			return {"status": "unknown", "refund_reference": "", "reason": str(error)}
		if error.status == BAD_REQUEST:
			return {"status": "declined", "refund_reference": "", "reason": error.reason}
		raise
	state = str(made.get("status") or "").upper()
	approved = state == helcim_client.APPROVED
	return {
		"status": "refunded" if approved else "declined",
		"refund_reference": str(made.get("transactionId") or ""),
		"reason": "" if approved else state,
	}


def refund_or_reverse(
	token: str, payment_reference: str, amount: float, refund_reference: str, *, whole: bool
) -> helcim_client.Json:
	try:
		return helcim_client.refund_once(token, payment_reference, amount, SERVER_IP, refund_reference)
	except helcim_client.HelcimError as error:
		if error.status != BAD_REQUEST or not whole:
			raise
		return helcim_client.reverse(token, payment_reference, SERVER_IP)
