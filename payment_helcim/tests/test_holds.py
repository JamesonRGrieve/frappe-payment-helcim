# SPDX-License-Identifier: AGPL-3.0-or-later
"""Auction holds (frappe-auction's Authorize at Bid contract): the request recorded and only its payer may use
it, a HelcimPay.js SUCCESS preauthorisation checked (hash, approved, preauth, amount, currency) and the caller
told either way, and the capture and reversal bodies Helcim's reference documents; the session, capture and
reversal against recorded Helcim exchanges (tests/replay.py), the endpoints, and the hold page. The live preauth,
capture and reverse calls are part of the test-account go-live gate."""

import json
from typing import TYPE_CHECKING, cast

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import fmt_money
from payment_helcim import api, helcim_client, holds
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import SESSION_CACHE_PREFIX
from payment_helcim.templates.pages import helcim_hold as hold_page
from payment_helcim.tests import helpers
from payment_helcim.tests.replay import Replay

if TYPE_CHECKING:
	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings

GATEWAY = "_Test Helcim Holds"
PAYER = "hold.buyer@example.com"
SECRET = "secret-token-1"
TOKEN = "checkout-token-1"
CALLS: list[tuple[str, str, str]] = []


def record_authorized(docname: str, reference: str) -> None:
	CALLS.append(("authorized", docname, reference))


def record_failed(docname: str, reason: str) -> None:
	CALLS.append(("failed", docname, reason))


def success(hash_secret: str = SECRET, **overrides: str) -> str:
	data = {
		"transactionId": "20163175",
		"type": "preauth",
		"status": "APPROVED",
		"amount": "50.00",
		"currency": "CAD",
		**overrides,
	}
	# Helcim's own key order, kept (frappe.as_json would sort the keys and so change what the hash covers).
	return json.dumps({"data": data, "hash": helcim_client.response_hash(data, hash_secret)})


class TestHelcimHolds(FrappeTestCase):
	settings: HelcimSettings
	replay: Replay

	def setUp(self) -> None:
		frappe.set_user("Administrator")
		CALLS.clear()
		self.settings = helpers.ensure_settings(GATEWAY, api_token="token")
		self.replay = cast("Replay", None)  # set by helcim()

	def tearDown(self) -> None:
		helcim_client.transport = helcim_client.requests.request
		frappe.cache.delete_value(SESSION_CACHE_PREFIX + TOKEN)
		frappe.cache.delete_value(SESSION_CACHE_PREFIX + "checkout-token-hold")
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def helcim(self, *fixtures: str) -> Replay:
		self.replay = Replay.of(*fixtures)
		helcim_client.transport = self.replay
		return self.replay

	def start(self) -> str:
		url = self.settings.get_hold_url(
			amount=50.0,
			currency="CAD",
			title="Booster box",
			description="Held for your bid on Booster box",
			payer_email=PAYER,
			reference_doctype="Auction Bid",
			reference_docname="bid-1",
			on_authorized="payment_helcim.tests.test_holds.record_authorized",
			on_failed="payment_helcim.tests.test_holds.record_failed",
			return_url="https://shop.example/auctions/booster-box",
		)
		self.assertIn("/helcim_hold?request=", url)
		request = url.split("request=", 1)[1]
		frappe.cache.set_value(SESSION_CACHE_PREFIX + TOKEN, {"hold_request": request, "secret": SECRET})
		return request

	def test_an_approved_preauth_tells_the_caller_its_transaction(self) -> None:
		request = self.start()
		result = holds.confirm(request, TOKEN, success(), PAYER)
		self.assertEqual(result, {"ok": True, "return_url": "https://shop.example/auctions/booster-box"})
		self.assertEqual(CALLS, [("authorized", "bid-1", "20163175")])
		self.assertEqual(frappe.db.get_value("Integration Request", request, "status"), "Authorized")
		self.assertFalse(holds.confirm(request, TOKEN, success(), PAYER)["ok"])

	def test_anything_but_this_requests_approved_preauth_fails(self) -> None:
		for wrong in (
			success(type="purchase"),
			success(status="DECLINED"),
			success(amount="40.00"),
			success(currency="USD"),
			success(hash_secret="another-secret"),
		):
			request = self.start()
			CALLS.clear()
			self.assertFalse(holds.confirm(request, TOKEN, wrong, PAYER)["ok"])
			self.assertEqual([call[:2] for call in CALLS], [("failed", "bid-1")])
			self.assertEqual(frappe.db.get_value("Integration Request", request, "status"), "Failed")

	def test_only_the_payer_may_use_the_request(self) -> None:
		request = self.start()
		with self.assertRaises(frappe.PermissionError):
			holds.confirm(request, TOKEN, success(), "someone.else@example.com")

	def test_capture_and_reverse_bodies_follow_helcims_reference(self) -> None:
		self.assertEqual(
			helcim_client.capture_body("20163175", 41, "203.0.113.5"),
			{"preAuthTransactionId": 20163175, "amount": 41.0, "ipAddress": "203.0.113.5"},
		)
		self.assertEqual(
			helcim_client.reverse_body("20163175", "203.0.113.5"),
			{"cardTransactionId": 20163175, "ipAddress": "203.0.113.5"},
		)
		self.assertEqual(
			helcim_client.initialize_body(50, "cad", helcim_client.PREAUTH)["paymentType"], "preauth"
		)

	def test_the_hold_contract_is_complete(self) -> None:
		self.assertEqual(self.settings.max_hold_days, helcim_client.HOLD_DAYS)
		for method in ("get_hold_url", "release_hold", "capture_hold"):
			self.assertTrue(callable(getattr(self.settings, method)))

	def test_the_payer_starts_a_preauth_for_the_requests_own_amount(self) -> None:
		request = self.start()
		self.helcim("initialize_preauth")
		frappe.set_user(PAYER)
		self.assertEqual(api.start_hold(request), {"checkout_token": "checkout-token-hold"})
		self.replay.assert_done()
		self.assertEqual(
			frappe.cache.get_value(SESSION_CACHE_PREFIX + "checkout-token-hold"),
			{"hold_request": request, "secret": "secret-token-hold"},
		)

	def test_a_preauth_helcim_refuses_tells_the_payer_to_try_later(self) -> None:
		request = self.start()
		self.helcim("initialize_refused")
		self.replay.pending[0]["request"] = {"paymentType": "preauth", "amount": 50.0, "currency": "CAD"}
		frappe.set_user(PAYER)
		with self.assertRaises(frappe.ValidationError):
			api.start_hold(request)
		self.replay.assert_done()
		frappe.set_user("Administrator")
		self.assertTrue(frappe.db.exists("Error Log", {"method": "Helcim hold initialisation failed"}))

	def test_a_handled_hold_is_not_started_again(self) -> None:
		request = self.start()
		holds.confirm(request, TOKEN, success(), PAYER)
		with self.assertRaises(frappe.ValidationError):
			holds.session(request, PAYER)

	def test_the_payer_confirms_through_the_endpoint(self) -> None:
		request = self.start()
		frappe.set_user(PAYER)
		self.assertTrue(api.confirm_hold(request, TOKEN, success())["ok"])
		self.assertEqual(CALLS, [("authorized", "bid-1", "20163175")])

	def test_capturing_less_than_held(self) -> None:
		self.helcim("capture")
		self.assertEqual(self.settings.capture_hold("20163175", 41.0, "CAD"), "20163180")
		self.replay.assert_done()

	def test_capturing_in_a_currency_helcim_lacks_is_refused(self) -> None:
		with self.assertRaises(frappe.ValidationError):
			self.settings.capture_hold("20163175", 41.0, "EUR")

	def test_release_reverses_the_preauth(self) -> None:
		self.helcim("reverse")
		self.settings.release_hold("20163175")
		self.replay.assert_done()

	def test_another_services_request_is_not_a_hold(self) -> None:
		other = frappe.get_doc(
			{
				"doctype": "Integration Request",
				"integration_request_service": "Elsewhere",
				"status": "Queued",
				"data": frappe.as_json({"payer_email": PAYER}),
			}
		).insert(ignore_permissions=True)
		with self.assertRaises(frappe.DoesNotExistError):
			holds.pending(cast("str", other.name), PAYER)

	def test_the_hold_page_sends_a_guest_to_log_in(self) -> None:
		request = self.start()
		frappe.set_user("Guest")
		with self.assertRaises(frappe.Redirect):
			helpers.page_context(self, hold_page, request=request)
		self.assertEqual(
			frappe.local.flags.redirect_location, f"/login?redirect-to=/helcim_hold?request={request}"
		)

	def test_the_hold_page_shows_the_holds_own_amount(self) -> None:
		request = self.start()
		frappe.set_user(PAYER)
		context = helpers.page_context(self, hold_page, request=request, amount="0.01")
		self.assertEqual(context.request, request)
		self.assertTrue(context.waiting)
		self.assertEqual(context.title, "Booster box")
		self.assertEqual(context.amount, fmt_money(50, currency="CAD"))
		self.assertEqual(context.return_url, "https://shop.example/auctions/booster-box")
		self.assertEqual(context.pay_js_url, helcim_client.PAY_JS_URL)
