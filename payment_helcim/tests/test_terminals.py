# SPDX-License-Identifier: AGPL-3.0-or-later
"""Helcim Smart Terminal with Helcim replaced by recorded exchanges (fixtures/terminal_*.json, validated against
Helcim's API definitions): an amount sent once, how it ended read from the card transactions, cancellations from the
webhook, debit refunded on the terminal and credit without it, and a payment refunded or reversed."""

import time
from typing import TYPE_CHECKING, cast
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase
from payment_helcim import helcim_client, terminals
from payment_helcim.tests import helpers
from payment_helcim.tests.replay import Replay, unreachable

if TYPE_CHECKING:
	from collections.abc import Callable

	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

SALE, REFUND = "till-1", "till-2"
CARD = "4242424242"
KEYS = (
	f"sent:{SALE}",
	f"sent:{REFUND}",
	"refund:refund-1",
	f"refund:{REFUND}",
	f"refunding:{CARD}",
	f"cancelled:{SALE}",
	"cancelled:F44Y",
)


class TestTerminals(FrappeTestCase):
	def setUp(self) -> None:
		self.settings: HelcimSettings = helpers.ensure_settings("_Test Helcim Terminals", api_token="token")
		self.enterContext(mock.patch.object(terminals, "today", return_value="2026-12-20"))
		self.forget()
		self.addCleanup(self.forget)

	def forget(self) -> None:
		for key in KEYS:
			frappe.cache.delete_value(terminals.CACHE_PREFIX + key)

	def helcim[T](self, call: Callable[[], T], *fixtures: str) -> T:
		"""What ``call`` answers while Helcim answers with the fixtures, all of which it has to use."""
		replay = Replay.of(*fixtures)
		with mock.patch.object(helcim_client, "transport", replay):
			found = call()
		replay.assert_done()
		return found

	def pay(self) -> terminals.TerminalPayment:
		return self.settings.start_terminal_payment(
			terminal="F44Y", amount=42, currency="CAD", charge_reference=SALE, description="INV-1"
		)

	def refund(self) -> terminals.TerminalPayment:
		return self.settings.start_terminal_refund(
			"601", terminal="F44Y", amount=42, currency="CAD", charge_reference=REFUND, description="INV-1"
		)

	def refund_charge(self, amount: float = 42) -> terminals.CardRefund:
		return self.settings.refund_charge("601", amount, "CAD", "refund-1")

	def check(self, reference: str) -> terminals.TerminalPayment:
		return self.settings.check_terminal_payment(reference)

	def sent(self) -> str:
		answer = self.helcim(self.pay, "terminal_sent")
		self.assertEqual(answer["status"], "waiting")
		return answer["terminal_reference"]

	def test_an_amount_is_sent_once_and_paid(self) -> None:
		reference = self.sent()
		# The same number again only asks.
		self.assertEqual(self.helcim(self.pay, "terminal_waiting")["status"], "waiting")
		self.assertEqual(
			self.helcim(lambda: self.check(reference), "terminal_paid"),
			{
				"status": "paid",
				"terminal_reference": reference,
				"payment_reference": "601",
				"amount": "42.0",
				"brand": "Interac",
				"last_four": "4242",
				"reason": "",
			},
		)
		declined = self.helcim(lambda: self.check(reference), "terminal_declined")
		self.assertEqual((declined["status"], declined["reason"]), ("declined", "DECLINED"))

	def test_a_terminal_that_is_off_took_nothing(self) -> None:
		with self.assertRaises(helcim_client.HelcimError):
			self.helcim(self.pay, "terminal_not_listening")
		self.assertTrue(self.sent())

	def test_a_lost_answer_is_unknown_and_never_sent_again(self) -> None:
		lost = self.helcim(self.pay, "terminal_unsettled")
		self.assertEqual(lost["status"], "unknown")
		self.assertEqual(self.helcim(self.pay, "terminal_paid")["status"], "paid")
		self.forget()
		with mock.patch.object(helcim_client, "transport", unreachable):
			self.assertEqual(self.pay()["status"], "unknown")
			checked = self.check(lost["terminal_reference"])
			self.assertEqual(
				(checked["status"], checked["terminal_reference"]), ("unknown", lost["terminal_reference"])
			)
			self.assertEqual(self.refund()["status"], "unknown")
			self.assertEqual(self.refund_charge()["status"], "unknown")
		reference = lost["terminal_reference"]
		self.assertEqual(
			self.helcim(lambda: self.check(reference), "terminal_check_unsettled")["status"], "unknown"
		)
		self.assertEqual(self.helcim(self.refund, "terminal_refund_unsettled")["status"], "unknown")

	def test_a_fault_of_ours_is_raised(self) -> None:
		reference = self.sent()
		with self.assertRaises(helcim_client.HelcimError):
			self.helcim(lambda: self.check(reference), "terminal_check_refused")
		with self.assertRaises(helcim_client.HelcimError):
			self.helcim(self.refund, "terminal_refund_refused")
		with self.assertRaises(helcim_client.HelcimError):
			self.helcim(self.refund_charge, "charge_refund_unauthorized")
		with self.assertRaises(helcim_client.HelcimError):
			self.check("not-a-reference")
		with self.assertRaises(frappe.ValidationError):
			self.settings.start_terminal_payment(
				terminal="F44Y", amount=1, currency="EUR", charge_reference="r", description=""
			)

	def test_a_cancellation_on_the_terminal_comes_by_webhook(self) -> None:
		reference = self.sent()
		asked = self.helcim(lambda: self.settings.cancel_terminal_payment(reference), "terminal_waiting")
		self.assertEqual(asked["status"], "waiting")
		self.assertIn("on the terminal itself", asked["reason"])
		terminals.keep_cancellation({"deviceCode": "F44Y", "invoiceNumber": SALE})
		ended = self.helcim(lambda: self.settings.cancel_terminal_payment(reference), "terminal_waiting")
		self.assertEqual(ended["status"], "cancelled")

	def test_a_request_without_a_transaction_can_be_given_up(self) -> None:
		reference = self.sent()
		self.assertTrue(self.known("terminal_paid"))
		later = time.time() + terminals.GIVE_UP_SECONDS + 5
		with mock.patch.object(terminals.time, "time", return_value=later):
			ended = self.helcim(lambda: self.settings.cancel_terminal_payment(reference), "terminal_waiting")
		self.assertEqual(ended["status"], "cancelled")
		# Paid after all: nobody expects it any more, so the webhook reports it.
		self.assertFalse(self.known("terminal_paid"))

	def known(self, fixture: str) -> bool:
		"""Whether the webhook would know the transaction the fixture lists first."""
		transaction = cast("list[helcim_client.Json]", self.listed(fixture))[0]
		with mock.patch.object(helcim_client, "card_transaction", return_value=transaction):
			return terminals.was_sent_here(self.settings, "601")

	def listed(self, fixture: str) -> object:
		replay = Replay.of(fixture)
		return replay.pending[0]["response"]

	def test_the_webhook_knows_what_this_site_sent(self) -> None:
		self.assertFalse(self.known("terminal_paid"))
		self.assertTrue(self.known("terminal_declined"))
		self.assertFalse(self.known("terminal_refund_waiting"))
		self.helcim(self.refund, "terminal_refund_sent")
		self.assertTrue(self.known("terminal_refund_waiting"))
		with mock.patch.object(helcim_client, "transport", unreachable):
			self.assertFalse(terminals.was_sent_here(self.settings, "601"))

	def test_debit_is_refunded_on_the_terminal(self) -> None:
		sent = self.helcim(self.refund, "terminal_refund_sent")
		reference = sent["terminal_reference"]
		self.assertEqual(sent["status"], "waiting")
		self.assertEqual(
			self.helcim(lambda: self.check(reference), "terminal_refund_waiting")["status"], "waiting"
		)
		refunded = self.helcim(lambda: self.check(reference), "terminal_refund_paid")
		self.assertEqual(
			(refunded["status"], refunded["payment_reference"], refunded["amount"]), ("paid", "606", "42.0")
		)
		terminals.keep_cancellation({"deviceCode": "F44Y", "invoiceNumber": ""})
		self.assertEqual(
			self.helcim(lambda: self.check(reference), "terminal_refund_waiting")["status"], "cancelled"
		)

	def test_credit_is_refunded_without_the_card(self) -> None:
		original = cast("helcim_client.Json", Replay.of("charge_refunded").pending[0]["response"])
		with mock.patch.object(helcim_client, "card_transaction", return_value=original):
			with mock.patch.object(terminals, "refund_charge") as refund:
				refund.return_value = {"status": "refunded", "refund_reference": "606", "reason": ""}
				refunded = self.refund()
				refund.return_value = {"status": "declined", "refund_reference": "", "reason": "No"}
				declined = self.refund()
		self.assertEqual(
			(refunded["status"], refunded["payment_reference"], refunded["amount"]), ("paid", "606", "42")
		)
		self.assertEqual((declined["status"], declined["reason"]), ("declined", "No"))

	def test_a_charge_is_refunded_once(self) -> None:
		refunded = {"status": "refunded", "refund_reference": "606", "reason": ""}
		self.assertEqual(self.helcim(self.refund_charge, "charge_refunded"), refunded)
		self.forget()
		self.assertEqual(self.helcim(self.refund_charge, "charge_refund_unsettled")["status"], "unknown")
		self.assertEqual(self.helcim(self.refund_charge, "charge_refund_found"), refunded)

	def test_a_declined_refund(self) -> None:
		declined = self.helcim(self.refund_charge, "charge_refund_declined")
		self.assertEqual((declined["status"], declined["reason"]), ("declined", "DECLINED"))

	def test_a_payment_of_the_same_day_is_reversed_whole(self) -> None:
		self.assertEqual(
			self.helcim(self.refund_charge, "charge_reversed"),
			{"status": "refunded", "refund_reference": "607", "reason": ""},
		)
		self.forget()
		part = self.helcim(lambda: self.refund_charge(10), "charge_part_refund_refused")
		self.assertEqual((part["status"], part["reason"]), ("declined", "Card batch is open"))
