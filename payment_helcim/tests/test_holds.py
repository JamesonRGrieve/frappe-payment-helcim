# SPDX-License-Identifier: AGPL-3.0-or-later
"""Auction holds (frappe-auction's Authorize at Bid contract): the request recorded and only its payer may use
it, a HelcimPay.js SUCCESS preauthorisation checked (hash, approved, preauth, amount, currency) and the caller
told either way, and the capture and reversal bodies Helcim's reference documents. The live preauth, capture and
reverse calls are part of the test-account go-live gate, not mocked."""

import json

import frappe
from frappe.tests.utils import FrappeTestCase

from payment_helcim import helcim_client, holds
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import SESSION_CACHE_PREFIX

GATEWAY = "_Test Helcim Holds"
PAYER = "hold.buyer@example.com"
SECRET = "secret-token-1"
TOKEN = "checkout-token-1"
CALLS = []


def record_authorized(docname, reference):
	CALLS.append(("authorized", docname, reference))


def record_failed(docname, reason):
	CALLS.append(("failed", docname, reason))


def success(hash_secret=SECRET, **overrides):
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
	def setUp(self):
		frappe.set_user("Administrator")
		CALLS.clear()
		if not frappe.db.exists("Helcim Settings", GATEWAY):
			frappe.get_doc(
				{"doctype": "Helcim Settings", "gateway_name": GATEWAY, "api_token": "token"}
			).insert()
		self.settings = frappe.get_doc("Helcim Settings", GATEWAY)

	def tearDown(self):
		frappe.cache.delete_value(SESSION_CACHE_PREFIX + TOKEN)
		frappe.db.rollback()

	def start(self):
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

	def test_an_approved_preauth_tells_the_caller_its_transaction(self):
		request = self.start()
		result = holds.confirm(request, TOKEN, success(), PAYER)
		self.assertEqual(result, {"ok": True, "return_url": "https://shop.example/auctions/booster-box"})
		self.assertEqual(CALLS, [("authorized", "bid-1", "20163175")])
		self.assertEqual(frappe.db.get_value("Integration Request", request, "status"), "Authorized")
		self.assertFalse(holds.confirm(request, TOKEN, success(), PAYER)["ok"])

	def test_anything_but_this_requests_approved_preauth_fails(self):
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

	def test_only_the_payer_may_use_the_request(self):
		request = self.start()
		with self.assertRaises(frappe.PermissionError):
			holds.confirm(request, TOKEN, success(), "someone.else@example.com")

	def test_capture_and_reverse_bodies_follow_helcims_reference(self):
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

	def test_the_hold_contract_is_complete(self):
		self.assertEqual(self.settings.max_hold_days, helcim_client.HOLD_DAYS)
		for method in ("get_hold_url", "release_hold", "capture_hold"):
			self.assertTrue(callable(getattr(self.settings, method)))
