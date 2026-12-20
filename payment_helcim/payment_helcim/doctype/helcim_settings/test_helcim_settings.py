# SPDX-License-Identifier: AGPL-3.0-or-later
"""Helcim Settings + client tests. The webhook vector is the published Svix example (Helcim webhooks
use the same "id.timestamp.body" HMAC-SHA256 scheme with a base64 secret). The live initialize /
confirm / refund path is exercised against a Helcim test account (the go-live gate), not mocked."""

import hashlib
import json
from typing import TYPE_CHECKING, cast

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import get_url
from payment_helcim import helcim_client
from payment_helcim.api import payable_request
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import unwrap_event
from payment_helcim.tests import schema
from payment_helcim.tests.helpers import ensure_settings
from payment_helcim.tests.replay import Replay, Response, unreachable

SVIX_SECRET = "MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw"
SVIX_ID = "msg_p5jXN8AQM9LWM0D4loKWxJek"
SVIX_TIMESTAMP = "1614265330"
SVIX_BODY = '{"test": 2432232314}'
SVIX_SIGNATURE = "v1,g0hM9SsE+OTPJTGt/tmIKtSyZlE3uFJELVlNIOLJ1OE="
GATEWAY = "_Test Helcim"

if TYPE_CHECKING:
	from erpnext.accounts.doctype.payment_request.payment_request import PaymentRequest


class TestHelcimSettingsSchema(schema.SchemaCase):
	DOCTYPE = "Helcim Settings"


class TestHelcimClient(FrappeTestCase):
	def test_webhook_signature_vector(self) -> None:
		self.assertTrue(
			helcim_client.is_valid_webhook(SVIX_SECRET, SVIX_ID, SVIX_TIMESTAMP, SVIX_BODY, SVIX_SIGNATURE)
		)
		# any one of several space-separated signatures may match (key rotation)
		self.assertTrue(
			helcim_client.is_valid_webhook(
				SVIX_SECRET, SVIX_ID, SVIX_TIMESTAMP, SVIX_BODY, "v1,AAAA " + SVIX_SIGNATURE
			)
		)

	def test_webhook_signature_rejects_mismatch(self) -> None:
		for args in (
			(SVIX_SECRET, SVIX_ID, "1614265331", SVIX_BODY, SVIX_SIGNATURE),
			(SVIX_SECRET, "msg_other", SVIX_TIMESTAMP, SVIX_BODY, SVIX_SIGNATURE),
			(SVIX_SECRET, SVIX_ID, SVIX_TIMESTAMP, '{"test": 2432232315}', SVIX_SIGNATURE),
			("b3RoZXItc2VjcmV0", SVIX_ID, SVIX_TIMESTAMP, SVIX_BODY, SVIX_SIGNATURE),
			(SVIX_SECRET, SVIX_ID, SVIX_TIMESTAMP, SVIX_BODY, None),
			("", SVIX_ID, SVIX_TIMESTAMP, SVIX_BODY, SVIX_SIGNATURE),
			("abc", SVIX_ID, SVIX_TIMESTAMP, SVIX_BODY, SVIX_SIGNATURE),  # not base64: bad padding
		):
			self.assertFalse(helcim_client.is_valid_webhook(*args))

	def test_response_hash_matches_helcim_recipe(self) -> None:
		data = {
			"transactionId": "20163175",
			"status": "APPROVED",
			"amount": "25.50",
			"currency": "CAD",
			"cardHolderName": "Zoë Example",
		}
		expected = hashlib.sha256(
			(json.dumps(data, separators=(",", ":"), ensure_ascii=True) + "secret").encode()
		).hexdigest()
		self.assertEqual(helcim_client.response_hash(data, "secret"), expected)
		self.assertIn("\\u00eb", json.dumps(data, separators=(",", ":"), ensure_ascii=True))
		self.assertTrue(helcim_client.is_valid_response(data, expected, "secret"))

	def test_response_hash_rejects_tampering(self) -> None:
		data = {"transactionId": "1", "status": "APPROVED", "amount": "25.50", "currency": "CAD"}
		good = helcim_client.response_hash(data, "secret")
		self.assertFalse(helcim_client.is_valid_response({**data, "amount": "0.01"}, good, "secret"))
		self.assertFalse(helcim_client.is_valid_response(data, good, "other-secret"))
		self.assertFalse(helcim_client.is_valid_response(data, None, "secret"))
		self.assertFalse(helcim_client.is_valid_response(None, good, "secret"))

	def test_unwrap_event_shapes(self) -> None:
		inner = {"transactionId": "1", "status": "APPROVED"}
		for message in ({"data": inner, "hash": "h"}, {"data": {"data": inner, "hash": "h"}}):
			self.assertEqual(unwrap_event(json.dumps(message)), (inner, "h"))
			self.assertEqual(unwrap_event(message), (inner, "h"))
		self.assertEqual(unwrap_event("[]"), (None, None))

	def test_money_and_bodies(self) -> None:
		self.assertEqual(helcim_client.money("10.005"), 10.01)
		self.assertEqual(
			helcim_client.initialize_body("25.5", "cad"),
			{"paymentType": "purchase", "amount": 25.5, "currency": "CAD"},
		)
		self.assertEqual(
			helcim_client.refund_body("20163175", "25.50", "203.0.113.5"),
			{"originalTransactionId": 20163175, "amount": 25.5, "ipAddress": "203.0.113.5"},
		)
		with self.assertRaises(ValueError):
			helcim_client.money(0)

	def test_idempotency_key_length(self) -> None:
		key = helcim_client.idempotency_key("refund", "20163175", "25.50")
		self.assertTrue(25 <= len(key) <= 36)
		self.assertEqual(key, helcim_client.idempotency_key("refund", "20163175", "25.50"))


class TestHelcimSettings(FrappeTestCase):
	def setUp(self) -> None:
		frappe.set_user("Administrator")
		ensure_settings(GATEWAY, api_token="test-token")

	def tearDown(self) -> None:
		helcim_client.transport = helcim_client.requests.request
		frappe.db.rollback()

	def test_webhook_url_is_built_from_the_site_and_the_gateway_name(self) -> None:
		settings = ensure_settings(GATEWAY)
		expected = get_url("/api/method/payment_helcim.api.webhook?gateway=_Test+Helcim")
		self.assertEqual(settings.webhook_url, expected)
		self.assertTrue(expected.startswith(("http://", "https://")))
		self.assertNotIn(":///", expected)
		self.assertEqual(settings.as_dict()["webhook_url"], expected)

	def connection(self, transport: helcim_client.Transport) -> str:
		helcim_client.transport = transport
		status = ensure_settings(GATEWAY).test_connection()
		stored, tested_on = cast(
			"tuple[str, object]",
			frappe.db.get_value("Helcim Settings", GATEWAY, ["connection_status", "connection_tested_on"]),
		)
		self.assertEqual(stored, status)
		self.assertIsNotNone(tested_on)
		return status

	def test_a_connection_test_helcim_answers_is_connected(self) -> None:
		self.assertEqual(self.connection(Replay.of("connection_test")), "Connected")

	def test_a_connection_test_helcim_refuses_is_failed(self) -> None:
		self.assertEqual(
			self.connection(Replay.of("connection_test_refused")),
			"Failed: Helcim /connection-test failed with HTTP 400",
		)

	def test_a_connection_test_that_cannot_reach_helcim_is_failed(self) -> None:
		self.assertEqual(self.connection(unreachable), "Failed: network unreachable")

	def test_save_registers_payment_gateway(self) -> None:
		self.assertEqual(
			frappe.db.get_value(
				"Payment Gateway", "Helcim-" + GATEWAY, ["gateway_settings", "gateway_controller"]
			),
			("Helcim Settings", GATEWAY),
		)

	def test_payment_url_targets_checkout_page(self) -> None:
		url = ensure_settings(GATEWAY).get_payment_url(
			reference_doctype="Payment Request", reference_docname="ACC-PRQ-1"
		)
		self.assertIn("/helcim_checkout?", url)
		self.assertIn("reference_docname=ACC-PRQ-1", url)

	def test_currency_validation(self) -> None:
		settings = ensure_settings(GATEWAY)
		settings.validate_transaction_currency("CAD")
		settings.validate_transaction_currency("USD")
		with self.assertRaises(frappe.ValidationError):
			settings.validate_transaction_currency("EUR")

	def test_api_token_is_stored_encrypted(self) -> None:
		self.assertNotEqual(frappe.db.get_value("Helcim Settings", GATEWAY, "api_token"), "test-token")
		self.assertEqual(ensure_settings(GATEWAY).get_password("api_token"), "test-token")

	def test_confirm_without_session_is_rejected(self) -> None:
		request = cast("PaymentRequest", frappe._dict(name="ACC-PRQ-NONE", grand_total=10, currency="CAD"))
		self.assertIsNone(ensure_settings(GATEWAY).confirm(request, "unknown-token", "{}"))

	def test_missing_payment_request_is_404(self) -> None:
		with self.assertRaises(frappe.DoesNotExistError):
			payable_request("ACC-PRQ-DOES-NOT-EXIST")

	def test_saving_again_keeps_one_payment_gateway(self) -> None:
		ensure_settings(GATEWAY).save()
		self.assertEqual(frappe.db.count("Payment Gateway", {"gateway": "Helcim-" + GATEWAY}), 1)


class TestHelcimTransport(FrappeTestCase):
	def tearDown(self) -> None:
		helcim_client.transport = helcim_client.requests.request

	def test_an_error_response_raises_with_helcims_detail(self) -> None:
		replay = Replay.of("initialize_refused")
		helcim_client.transport = replay
		with self.assertRaises(helcim_client.HelcimError) as raised:
			helcim_client.initialize("test-token", 30, "USD")
		self.assertEqual(raised.exception.detail, {"errors": ["Merchant account cannot process USD"]})

	def test_errors_in_a_success_response_raise(self) -> None:

		def invalid(*_args: object, **_kwargs: object) -> Response:
			return Response(200, {"errors": ["Invalid amount"]})

		helcim_client.transport = invalid
		with self.assertRaises(helcim_client.HelcimError):
			helcim_client.initialize("test-token", 30, "USD")

	def test_an_empty_response_is_an_empty_result(self) -> None:

		def empty(*_args: object, **_kwargs: object) -> Response:
			return Response(200, None)

		helcim_client.transport = empty
		self.assertEqual(helcim_client.initialize("test-token", 30, "USD"), {})
