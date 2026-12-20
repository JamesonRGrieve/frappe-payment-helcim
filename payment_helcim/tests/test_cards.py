# SPDX-License-Identifier: AGPL-3.0-or-later
"""Saved cards against the real test DB, with Helcim replaced by recorded exchanges (fixtures/card_*.json, validated
against Helcim's API definitions): a card kept from Helcim's signed answer and the caller told, who may use a link, and
a saved card charged once, declined, left unknown and forgotten."""

import json
from datetime import timedelta
from typing import TYPE_CHECKING
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import now_datetime
from payment_helcim import api, cards, helcim_client
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import SESSION_CACHE_PREFIX
from payment_helcim.templates.pages import helcim_card as card_page
from payment_helcim.tests import helpers
from payment_helcim.tests.replay import Replay, unreachable

if TYPE_CHECKING:
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

GATEWAY = "_Test Helcim Cards"
BACK = "https://shop.example/me"
CARD_TOKEN = "27f2a0a5c2d0e3a1b6a8e9"
CARD = f"CST1000|{CARD_TOKEN}"
TOKEN, SECRET = "checkout-token-card", "secret-token-card"
SAVED: list[tuple[str, cards.SavedCard]] = []
FAILED: list[tuple[str, str]] = []


def record_saved(docname: str, card: cards.SavedCard) -> None:
	SAVED.append((docname, card))


def record_failed(docname: str, reason: str) -> None:
	FAILED.append((docname, reason))


def success(hash_secret: str = SECRET, **overrides: str) -> str:
	data = {
		"transactionId": "20163200",
		"type": "verify",
		"status": "APPROVED",
		"amount": "0",
		"currency": "CAD",
		"cardToken": CARD_TOKEN,
		"cardNumber": "4242424242",
		"cardType": "VI",
		"customerCode": "CST1000",
		**overrides,
	}
	return json.dumps({"data": data, "hash": helcim_client.response_hash(data, hash_secret)})


class TestHelcimCards(FrappeTestCase):
	settings: HelcimSettings
	replay: Replay

	def setUp(self) -> None:
		frappe.set_user("Administrator")
		SAVED.clear()
		FAILED.clear()
		self.settings = helpers.ensure_settings(GATEWAY, api_token="token")
		self.replay = Replay()

	def tearDown(self) -> None:
		helcim_client.transport = helcim_client.requests.request
		frappe.cache.delete_value(SESSION_CACHE_PREFIX + TOKEN)
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def helcim(self, *fixtures: str) -> None:
		self.replay = Replay.of(*fixtures)
		helcim_client.transport = self.replay

	def start(self) -> tuple[str, str]:
		"""A new link's request and key."""
		url = self.settings.get_card_url(
			title="Monthly dues",
			description="Charged on the first of each month",
			currency="CAD",
			payer_name="Robin Buyer",
			payer_email="buyer@example.com",
			reference_doctype="Payment Permission",
			reference_docname="permission-1",
			on_saved="payment_helcim.tests.test_cards.record_saved",
			on_failed="payment_helcim.tests.test_cards.record_failed",
			return_url=BACK,
		)
		self.assertEqual(urlsplit(url).path, "/helcim_card")
		query = parse_qs(urlsplit(url).query)
		return query["request"][0], query["key"][0]

	def opened(self) -> tuple[str, str]:
		"""A link whose customer has Helcim's window open."""
		request, key = self.start()
		self.helcim("card_session")
		self.assertEqual(api.start_card(request, key), {"checkout_token": TOKEN})
		self.replay.assert_done()
		return request, key

	def charge(self) -> cards.CardCharge:
		return self.settings.charge_card(CARD, 42, "CAD", "charge-1", "December dues")

	def test_a_guest_with_the_link_saves_a_card_once(self) -> None:
		frappe.set_user("Guest")
		request, key = self.opened()
		self.helcim("card_kept")
		self.assertEqual(api.confirm_card(request, key, TOKEN, success()), {"ok": True, "return_url": BACK})
		self.replay.assert_done()
		card = {"reference": CARD, "brand": "Visa", "last_four": "4242", "expires_on": "2028-02-29"}
		self.assertEqual(SAVED, [("permission-1", card)])
		self.assertFalse(api.confirm_card(request, key, TOKEN, success())["ok"])
		self.assertEqual(api.start_card(request, key), {"checkout_token": None})
		self.assertEqual(len(SAVED), 1)

	def test_anything_but_this_links_approved_card_is_refused(self) -> None:
		request, key = self.opened()
		for wrong in (
			success(type="purchase"),
			success(status="DECLINED"),
			success(cardToken=""),
			success(hash_secret="another-secret"),
		):
			self.assertFalse(cards.confirm(request, key, TOKEN, wrong)["ok"])
		self.assertFalse(cards.confirm(request, key, "another-token", success())["ok"])
		other, other_key = self.start()
		self.assertFalse(cards.confirm(other, other_key, TOKEN, success())["ok"])
		self.assertEqual((SAVED, FAILED), ([], []))

	def test_a_card_is_kept_even_when_its_expiry_cannot_be_read(self) -> None:
		for trouble in (unreachable, Replay.of("card_gone")):
			request, key = self.opened()
			helcim_client.transport = trouble
			self.assertTrue(cards.confirm(request, key, TOKEN, success())["ok"])
			self.assertEqual(SAVED.pop()[1]["expires_on"], "")

	def test_expiries(self) -> None:
		expected = {"1229": "2029-12-31", "": "", "12/29": "", "1329": "", "0029": ""}
		self.assertEqual({given: cards.last_day(given) for given in expected}, expected)

	def test_a_link_opened_too_often_ends(self) -> None:
		request, key = self.start()
		output = frappe.as_json({"sessions": cards.MAX_SESSIONS})
		frappe.db.set_value("Integration Request", request, "output", output)
		self.assertIsNone(cards.session(request, key))
		self.assertEqual(FAILED, [("permission-1", "No card was accepted.")])

	def test_helcim_out_of_reach_says_so(self) -> None:
		request, key = self.start()
		helcim_client.transport = unreachable
		with self.assertRaisesRegex(frappe.ValidationError, "can't be saved right now"):
			api.start_card(request, key)

	def test_only_a_fresh_link_with_its_key_works(self) -> None:
		request, key = self.start()
		for name, secret in ((request, "wrong"), (request, "é"), ("nothing", key)):
			with self.assertRaises(frappe.DoesNotExistError):
				cards.pending(name, secret)
		later = now_datetime() + timedelta(days=cards.LINK_DAYS, minutes=1)
		with mock.patch.object(cards, "now_datetime", return_value=later):
			with self.assertRaises(frappe.DoesNotExistError):
				cards.pending(request, key)

	def test_the_page_shows_what_the_card_is_for(self) -> None:
		request, key = self.start()
		frappe.set_user("Guest")
		context = helpers.page_context(self, card_page, request=request, key=key)
		self.assertTrue(context.waiting)
		self.assertEqual((context.title, context.key, context.return_url), ("Monthly dues", key, BACK))

	def test_a_saved_card_is_charged_once(self) -> None:
		paid = {"status": "paid", "payment_reference": "501", "reason": ""}
		self.assertFalse(cards.was_charged_here("501"))
		for fixture in ("card_charged", "card_charged_before"):
			self.helcim(fixture)
			self.assertEqual(self.charge(), paid)
			self.replay.assert_done()
		self.assertEqual(frappe.db.count("Integration Request", {"request_id": "501"}), 1)
		self.assertTrue(cards.was_charged_here("501"))

	def test_declined_and_unknown_are_told_apart(self) -> None:
		for fixture, status, reference, reason in (
			("card_declined", "declined", "502", "DECLINED"),
			("card_declined_error", "declined", "", "Transaction Declined: DECLINED"),
			("card_unsettled", "unknown", "", "Helcim /payment/purchase failed with HTTP 500"),
		):
			with self.subTest(fixture):
				self.helcim(fixture)
				answer = {"status": status, "payment_reference": reference, "reason": reason}
				self.assertEqual(self.charge(), answer)
		helcim_client.transport = unreachable
		self.assertEqual(self.charge()["status"], "unknown")

	def test_a_fault_of_ours_is_raised_not_called_a_decline(self) -> None:
		self.helcim("card_charge_refused")
		with self.assertRaises(helcim_client.HelcimError):
			self.charge()
		with self.assertRaises(helcim_client.HelcimError):
			self.settings.charge_card("not-a-card", 42, "CAD", "charge-1")
		with self.assertRaises(frappe.ValidationError):
			self.settings.charge_card(CARD, 42, "EUR", "charge-1")

	def test_the_ways_helcim_words_an_error(self) -> None:
		for errors, reason in (("no", "no"), (["a", "b"], "a, b"), ({"amount": "bad"}, "bad"), (None, "")):
			self.assertEqual(helcim_client.HelcimError("x", {"errors": errors}).reason, reason)
		self.assertEqual(helcim_client.HelcimError("x", "text").reason, "")

	def test_forgetting_a_card_deletes_it_once(self) -> None:
		for fixture in ("card_deleted", "card_gone"):
			self.helcim(fixture)
			self.settings.forget_card(CARD)
			self.replay.assert_done()
