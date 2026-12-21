# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cards at the till on real invoices, with the gateway's terminal methods replaced by a terminal this test drives:
an amount sent once and put on the row, requests picked up again after a lost answer or a closed browser, refunds on a
return and on an abandoned draft, and what an invoice can't be submitted or deleted with."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, Unpack, cast
from unittest import mock

import frappe
from erpnext.tests.utils import ERPNextTestSuite
from frappe.model.base_document import get_controller
from frappe.utils import flt, today
from payment_helcim import till
from payment_helcim.tests import helpers

if TYPE_CHECKING:
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
	from payment_helcim.terminals import TerminalPayment, TerminalRequest

GATEWAY, MODE = "_Test Till Gateway", "_Test Terminal Card"
COMPANY, CUSTOMER, ITEM = "_Test Company", "_Test Customer", "_Test Service Item Till"
INVOICE = "Sales Invoice"


def ensure_gateway() -> None:
	"""The one gateway-specific part of this file."""
	helpers.ensure_settings(GATEWAY, api_token="test-token")


class FakeTerminal:
	"""Answers as the gateway's settings do. ``status`` is how the next request stands."""

	def __init__(self) -> None:
		self.status: Literal["waiting", "paid", "declined", "cancelled", "unknown"] = "waiting"
		self.sent: list[tuple[str, float, str]] = []
		self.refunded: list[str] = []
		self.amount: float = 0
		self.known: bool = True
		self.fault: bool = False

	def answer(self) -> TerminalPayment:
		if self.fault:
			raise till.GatewayError("refused")
		paid = self.status == "paid"
		return {
			"status": self.status,
			"terminal_reference": "T-1" if self.known else "",
			"payment_reference": f"PAY-{len(self.sent)}" if paid else "",
			"amount": str(self.amount) if paid else "0",
			"brand": "",
			"last_four": "",
			"reason": "",
		}

	def start(self, **request: Unpack[TerminalRequest]) -> TerminalPayment:
		self.amount = flt(request["amount"])
		self.sent.append((request["terminal"], self.amount, request["charge_reference"]))
		return self.answer()

	def refund(self, payment_reference: str, **request: Unpack[TerminalRequest]) -> TerminalPayment:
		self.refunded.append(payment_reference)
		return self.start(**request)

	def check(self, terminal_reference: str) -> TerminalPayment:
		del terminal_reference
		return self.answer()

	def cancel(self, terminal_reference: str) -> TerminalPayment:
		del terminal_reference
		if self.status == "waiting":
			self.status = "cancelled"
		return self.answer()


class TestTill(ERPNextTestSuite):
	def setUp(self) -> None:
		frappe.set_user("Administrator")
		self.enterContext(mock.patch.object(frappe.db, "commit"))
		self.terminal: FakeTerminal = FakeTerminal()
		self.enterContext(
			mock.patch.multiple(
				get_controller(till.SETTINGS),
				start_terminal_payment=self.terminal.start,
				start_terminal_refund=self.terminal.refund,
				check_terminal_payment=self.terminal.check,
				cancel_terminal_payment=self.terminal.cancel,
			)
		)
		self.bank: str = cast(
			"str",
			frappe.db.get_value("Account", {"company": COMPANY, "account_type": "Bank", "is_group": 0}),
		)
		if not frappe.db.exists("Mode of Payment", MODE):
			frappe.get_doc(
				{
					"doctype": "Mode of Payment",
					"mode_of_payment": MODE,
					"type": "Bank",
					"accounts": [{"company": COMPANY, "default_account": self.bank}],
				}
			).insert()
		if not frappe.db.exists("Item", ITEM):
			group = frappe.db.get_value("Item Group", {"is_group": 0})
			frappe.get_doc(
				{
					"doctype": "Item",
					"item_code": ITEM,
					"item_group": group,
					"stock_uom": "Nos",
					"is_stock_item": 0,
				}
			).insert()
		ensure_gateway()
		frappe.db.delete(till.TERMINAL)
		self.first: str = self.add_terminal("Counter")

	def add_terminal(self, name: str) -> str:
		row = frappe.get_doc(
			{
				"doctype": till.TERMINAL,
				"parent": GATEWAY,
				"parenttype": till.SETTINGS,
				"parentfield": "terminals",
				# Next in the list: a row saved alone has no place, and the till lists terminals in order.
				"idx": frappe.db.count(till.TERMINAL, {"parent": GATEWAY}) + 1,
				"terminal_name": name,
				"device": f"DEVICE-{name}",
				"mode_of_payment": MODE,
			}
		).insert()
		return str(row.name)

	def draft(self, amount: float, *, paid: float | None = None, against: str | None = None) -> SalesInvoice:
		doc = frappe.get_doc(
			{
				"doctype": INVOICE,
				"company": COMPANY,
				"customer": CUSTOMER,
				"currency": frappe.get_cached_value("Company", COMPANY, "default_currency"),
				"conversion_rate": 1,
				"posting_date": today(),
				"is_pos": 1,
				"is_return": 1 if amount < 0 else 0,
				"return_against": against,
				"items": [
					{
						"item_code": ITEM,
						"qty": -1 if amount < 0 else 1,
						"rate": abs(amount),
						"income_account": frappe.get_cached_value(
							"Company", COMPANY, "default_income_account"
						),
						"cost_center": frappe.get_cached_value("Company", COMPANY, "cost_center"),
					}
				],
				"payments": [
					{
						"mode_of_payment": MODE,
						"account": self.bank,
						"amount": amount if paid is None else paid,
					}
				],
			}
		)
		return cast("SalesInvoice", doc.insert())

	def again(self, doc: SalesInvoice) -> SalesInvoice:
		return frappe.get_doc(INVOICE, str(doc.name))

	def paid(self, amount: float = 50) -> SalesInvoice:
		doc = self.draft(amount)
		self.terminal.status = "paid"
		self.assertEqual(till.send(INVOICE, str(doc.name))["status"], "paid")
		return self.again(doc)

	def test_an_amount_is_sent_once_and_its_reference_is_on_the_row(self) -> None:
		doc = self.draft(50)
		name = str(doc.name)
		self.assertTrue(till.offered(INVOICE, name))
		sent = till.send(INVOICE, name)
		request = str(sent.get("request"))
		self.assertEqual((sent["status"], sent.get("amount")), ("waiting", 50))
		self.assertEqual(till.send(INVOICE, name).get("request"), request)
		self.assertEqual(self.terminal.sent, [("DEVICE-Counter", 50, request)])
		with self.assertRaisesRegex(frappe.ValidationError, "still waiting"):
			self.again(doc).submit()
		self.terminal.status = "paid"
		paid = till.watch(request)
		self.assertEqual(
			(paid["status"], paid.get("reference_no"), paid.get("amount")), ("paid", "PAY-1", 50)
		)
		self.assertEqual(till.watch(request), paid)
		self.assertEqual(till.stop(request), paid)
		saved = self.again(doc)
		self.assertEqual(saved.payments[0].reference_no, "PAY-1")
		with self.assertRaisesRegex(frappe.ValidationError, "Enter the amount"):
			till.send(INVOICE, name)
		saved.submit()
		with self.assertRaisesRegex(frappe.ValidationError, "already submitted"):
			till.send(INVOICE, name)

	def test_a_payment_missing_from_the_invoice_is_found_not_charged_again(self) -> None:
		doc = self.paid()
		# A browser that still had the old row saves it over the reference.
		doc.payments[0].reference_no = None
		doc.save()
		with self.assertRaisesRegex(frappe.ValidationError, "isn't on this invoice"):
			doc.submit()
		self.assertEqual(till.send(INVOICE, str(doc.name)).get("reference_no"), "PAY-1")
		self.assertEqual(len(self.terminal.sent), 1)

	def test_a_lost_answer_is_asked_for_again_with_the_same_reference(self) -> None:
		doc = self.draft(50)
		self.terminal.status, self.terminal.known = "unknown", False
		request = str(till.send(INVOICE, str(doc.name)).get("request"))
		self.assertEqual(till.stop(request)["status"], "unknown")
		self.terminal.status, self.terminal.known = "waiting", True
		self.assertEqual(till.watch(request)["status"], "waiting")
		self.assertEqual({reference for _device, _amount, reference in self.terminal.sent}, {request})

	def test_a_refusal_fails_only_a_request_that_never_started(self) -> None:
		doc = self.draft(50)
		self.terminal.fault = True
		refused = till.send(INVOICE, str(doc.name))
		self.assertEqual(refused["status"], "declined")
		self.assertIn("paired", str(refused.get("reason")))
		self.terminal.fault = False
		request = str(till.send(INVOICE, str(doc.name)).get("request"))
		self.assertNotEqual(request, refused.get("request"))
		self.terminal.fault = True
		self.assertEqual(till.watch(request)["status"], "unknown")
		self.assertEqual(frappe.db.get_value(till.REQUEST, request, "status"), till.WAITING)

	def test_the_cashier_cancels(self) -> None:
		doc = self.draft(50)
		request = str(till.send(INVOICE, str(doc.name)).get("request"))
		with self.assertRaisesRegex(frappe.ValidationError, "Cancel or refund"):
			till.check_deletion(doc)
		self.assertEqual(till.stop(request)["status"], "cancelled")
		self.assertIsNone(self.again(doc).payments[0].reference_no)
		self.again(doc).delete()

	def test_the_cashier_chooses_between_terminals(self) -> None:
		second = self.add_terminal("Bar")
		doc = self.draft(50)
		asked = till.send(INVOICE, str(doc.name))
		self.assertEqual([choice["name"] for choice in asked.get("choices") or []], [self.first, second])
		self.assertEqual(till.send(INVOICE, str(doc.name), "another")["status"], "choose")
		self.assertEqual(till.send(INVOICE, str(doc.name), second).get("terminal_name"), "Bar")

	def test_a_return_is_refunded_on_the_terminal(self) -> None:
		sale = self.paid()
		sale.submit()
		back = self.draft(-20, against=str(sale.name))
		refunded = till.send(INVOICE, str(back.name))
		self.assertEqual((refunded["status"], refunded.get("amount")), ("paid", -20))
		self.assertEqual(self.terminal.refunded, ["PAY-1"])
		saved = self.again(back)
		self.assertEqual(saved.payments[0].reference_no, "PAY-2")
		till.check_invoice(saved)
		for other in (self.draft(-60, against=str(sale.name)), self.draft(-5)):
			with self.assertRaisesRegex(frappe.ValidationError, "No terminal payment of"):
				till.send(INVOICE, str(other.name))

	def test_an_abandoned_invoice_gives_the_money_back(self) -> None:
		doc = self.paid()
		self.terminal.status = "waiting"
		given = till.give_back(INVOICE, str(doc.name))
		self.assertEqual(given["status"], "waiting")
		self.assertEqual(till.give_back(INVOICE, str(doc.name)).get("request"), given.get("request"))
		self.terminal.status = "paid"
		self.assertEqual(till.watch(str(given.get("request"))).get("amount"), -50)
		self.assertIsNone(self.again(doc).payments[0].reference_no)
		with self.assertRaisesRegex(frappe.ValidationError, "No terminal payment is left"):
			till.give_back(INVOICE, str(doc.name))
		till.check_deletion(self.again(doc))

	def test_a_refund_on_a_return_is_not_given_back(self) -> None:
		sale = self.paid()
		sale.submit()
		back = self.draft(-20, against=str(sale.name))
		till.send(INVOICE, str(back.name))
		with self.assertRaisesRegex(frappe.ValidationError, "No terminal payment is left"):
			till.give_back(INVOICE, str(back.name))

	def test_a_row_that_is_gone_is_left_alone(self) -> None:
		doc = self.draft(50)
		request = str(till.send(INVOICE, str(doc.name)).get("request"))
		frappe.db.delete("Sales Invoice Payment", {"parent": str(doc.name)})
		self.terminal.status = "paid"
		self.assertEqual(till.watch(request)["status"], "paid")

	def test_a_till_with_its_own_terminal_needs_its_approval(self) -> None:
		doc = self.draft(50)
		till.check_invoice(doc)
		frappe.db.set_value(till.TERMINAL, self.first, "pos_profile", "_Test Till Profile")
		self.assertEqual(till.terminals(doc), [])
		doc.pos_profile = "_Test Till Profile"
		with self.assertRaisesRegex(frappe.ValidationError, "hasn't been approved"):
			till.check_invoice(doc)
		doc.set("is_consolidated", 1)
		till.check_invoice(doc)

	def test_only_someone_who_may_change_the_invoice_uses_the_terminal(self) -> None:
		doc = self.draft(50)
		name = str(doc.name)
		request = str(till.send(INVOICE, name).get("request"))
		self.assertFalse(till.offered("ToDo", name))
		self.assertRaises(frappe.PermissionError, till.send, "ToDo", name)
		self.assertRaises(frappe.DoesNotExistError, till.watch, "nothing")
		frappe.set_user("Guest")
		self.addCleanup(frappe.set_user, "Administrator")
		self.assertRaises(frappe.PermissionError, till.offered, INVOICE, name)
		self.assertRaises(frappe.PermissionError, till.send, INVOICE, name)
		self.assertRaises(frappe.PermissionError, till.watch, request)
