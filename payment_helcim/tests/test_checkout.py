# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checkout on the real ERPNext test DB, with Helcim replaced by recorded exchanges (tests/replay.py): a session
started for the Payment Request's own amount, the modal's SUCCESS response checked before the request is settled
(approved, declined, tampered, a session that isn't this request's), requests that can't be paid, a guest
settled where the reference's hook leaves the request unpaid, Helcim's signed webhook, the manager's refund,
the card-transaction lookup, and the checkout page."""

import json
from typing import TYPE_CHECKING, Protocol, cast
from unittest import mock

import frappe
from erpnext.tests.utils import ERPNextTestSuite
from frappe.utils import fmt_money
from payment_helcim import api, cards, helcim_client
from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import SESSION_CACHE_PREFIX
from payment_helcim.templates.pages import helcim_checkout as checkout_page
from payment_helcim.tests import helpers
from payment_helcim.tests.replay import Replay, unreachable

if TYPE_CHECKING:
	from erpnext.accounts.doctype.payment_request.payment_request import PaymentRequest


class LogRow(Protocol):
	status: str
	output: str | None


GATEWAY = "_Test Helcim Checkout"
COMPANY = "_Test Company 1"
BANK = "_Test Bank USD - _TC1"
EMAIL = "buyer@example.com"
TOKEN = "checkout-token-pr"
SECRET = "secret-token-pr"
# A base64 verifier token, as Helcim issues them.
VERIFIER = "dGVzdC13ZWJob29rLXZlcmlmaWVyLXRva2Vu"


def success(
	amount: str = "30.00",
	currency: str = "USD",
	status: str = "APPROVED",
	transaction_id: str = "20163190",
	secret: str = SECRET,
) -> str:
	"""The modal's SUCCESS eventMessage, hashed as Helcim hashes it."""
	data = {
		"transactionId": transaction_id,
		"type": "purchase",
		"status": status,
		"amount": amount,
		"currency": currency,
	}
	return json.dumps({"data": data, "hash": helcim_client.response_hash(data, secret)})


class TestCheckout(ERPNextTestSuite):
	request: PaymentRequest
	request_name: str
	replay: Replay

	def setUp(self) -> None:
		frappe.set_user("Administrator")
		helpers.ensure_settings(GATEWAY, api_token="test-token", webhook_verifier_token=VERIFIER)
		gateway = "Helcim-" + GATEWAY
		self.account = frappe.db.get_value("Payment Gateway Account", {"payment_gateway": gateway})
		if not self.account:
			self.account = (
				frappe.get_doc(
					{
						"doctype": "Payment Gateway Account",
						"payment_gateway": gateway,
						"company": COMPANY,
						"payment_account": BANK,
						"currency": "USD",
					}
				)
				.insert()
				.name
			)
		self.request = self.payment_request()
		self.request_name = str(self.request.name)
		self.replay = cast("Replay", None)  # set by helcim()

	def tearDown(self) -> None:
		helcim_client.transport = helcim_client.requests.request
		frappe.cache.delete_value(SESSION_CACHE_PREFIX + TOKEN)
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def payment_request(self) -> PaymentRequest:
		from erpnext.accounts.doctype.payment_request.payment_request import make_payment_request
		from erpnext.selling.doctype.sales_order.test_sales_order import make_sales_order

		order = make_sales_order(
			company=COMPANY,
			warehouse="Stores - _TC1",
			customer="_Test Customer",
			currency="USD",
			item_code="_Test Item",
			qty=1,
			rate=30,
		)
		request = make_payment_request(
			dt="Sales Order",
			dn=order.name,
			payment_gateway_account=self.account,
			recipient_id=EMAIL,
			submit_doc=1,
			return_doc=1,
			mute_email=1,
		)
		self.assertEqual((request.grand_total, request.currency), (30, "USD"))
		return request

	def helcim(self, *fixtures: str) -> Replay:
		self.replay = Replay.of(*fixtures)
		helcim_client.transport = self.replay
		return self.replay

	def status(self) -> str:
		return cast("str", frappe.db.get_value("Payment Request", self.request_name, "status"))

	def paid_to(self) -> list[tuple[str, float]]:
		names = cast(
			"list[str]",
			frappe.get_all(
				"Payment Entry Reference",
				filters={"payment_request": self.request_name, "docstatus": 1},
				pluck="parent",
			),
		)
		fields = ["paid_to", "paid_amount"]
		return sorted(
			cast("tuple[str, float]", frappe.db.get_value("Payment Entry", name, fields))
			for name in set(names)
		)

	def checkout_log(self) -> list[LogRow]:
		return cast(
			"list[LogRow]",
			frappe.get_all(
				"Integration Request",
				filters={"reference_docname": self.request_name, "integration_request_service": "Helcim"},
				fields=["status", "output"],
				order_by="creation desc",
			),
		)

	def started(self) -> None:
		self.helcim("initialize_purchase")
		self.assertEqual(api.start_checkout(self.request_name), {"checkout_token": TOKEN})
		self.replay.assert_done()

	def test_a_session_is_started_for_the_requests_own_amount(self) -> None:
		self.started()
		self.assertEqual(
			frappe.cache.get_value(SESSION_CACHE_PREFIX + TOKEN),
			{"payment_request": self.request_name, "secret": SECRET},
		)
		self.assertEqual([log.status for log in self.checkout_log()], ["Queued"])

	def test_a_session_helcim_refuses_tells_the_payer_to_try_later(self) -> None:
		self.helcim("initialize_refused")
		with self.assertRaises(frappe.ValidationError):
			api.start_checkout(self.request_name)
		self.replay.assert_done()
		self.assertTrue(frappe.db.exists("Error Log", {"method": "Helcim checkout initialisation failed"}))

	def test_a_session_that_never_reaches_helcim_tells_the_payer_to_try_later(self) -> None:
		helcim_client.transport = unreachable
		with self.assertRaises(frappe.ValidationError):
			api.start_checkout(self.request_name)

	def test_an_approved_payment_settles_the_request(self) -> None:
		self.started()
		result = api.confirm_payment(self.request_name, TOKEN, success())
		self.assertEqual(
			result, {"redirect_to": f"payment-success?doctype=Payment%20Request&docname={self.request_name}"}
		)
		self.assertEqual(self.status(), "Paid")
		self.assertEqual(self.paid_to(), [(BANK, 30)])
		[log] = self.checkout_log()
		self.assertEqual(
			(log.status, json.loads(cast("str", log.output))["transaction_id"]), ("Completed", "20163190")
		)
		self.assertIsNone(frappe.cache.get_value(SESSION_CACHE_PREFIX + TOKEN))

	def test_a_declined_or_altered_payment_settles_nothing(self) -> None:
		for wrong in (
			success(status="DECLINED"),
			success(amount="0.01"),
			success(currency="CAD"),
			success(secret="another-secret"),
			json.dumps({"data": "not an object", "hash": "0"}),
		):
			self.started()
			result = api.confirm_payment(self.request_name, TOKEN, wrong)
			self.assertEqual(result, {"redirect_to": api.FAILED_PAGE})
			self.assertEqual(self.status(), "Requested")
			self.assertEqual(self.checkout_log()[0].status, "Failed")
		self.assertTrue(frappe.db.exists("Error Log", {"method": "Helcim response rejected"}))

	def test_another_requests_session_settles_nothing(self) -> None:
		session = {"payment_request": "ACC-PRQ-OTHER", "secret": SECRET}
		frappe.cache.set_value(SESSION_CACHE_PREFIX + TOKEN, session)
		result = api.confirm_payment(self.request_name, TOKEN, success())
		self.assertEqual(result, {"redirect_to": api.FAILED_PAGE})
		self.assertEqual(self.status(), "Requested")

	def test_a_session_with_no_recorded_attempt_still_settles(self) -> None:
		# The cache outlived its Integration Request (a restore, say): the payment is still checked and settled.
		session = {"payment_request": self.request_name, "secret": SECRET}
		frappe.cache.set_value(SESSION_CACHE_PREFIX + TOKEN, session)
		api.confirm_payment(self.request_name, TOKEN, success())
		self.assertEqual(self.status(), "Paid")
		self.assertEqual(self.checkout_log(), [])

	def test_a_request_for_another_gateway_is_refused(self) -> None:
		frappe.db.set_value("Payment Request", self.request_name, "payment_gateway", "Stripe-Other")
		with self.assertRaises(frappe.ValidationError):
			api.start_checkout(self.request_name)

	def test_a_paid_request_is_not_paid_twice(self) -> None:
		self.started()
		api.confirm_payment(self.request_name, TOKEN, success())
		with self.assertRaises(frappe.ValidationError):
			api.start_checkout(self.request_name)

	def test_a_guest_is_settled_when_the_hook_leaves_the_request_unpaid(self) -> None:
		# ERPNext's own Payment Request may have no on_payment_authorized hook; the payment is then recorded here,
		# as Administrator, since a guest paying an emailed link may not create a Payment Entry.
		request = frappe.get_doc("Payment Request", self.request_name)
		frappe.set_user("Guest")
		with mock.patch.object(request, "run_method", return_value=None):
			self.assertIsNone(api.settle(request))
		self.assertEqual(frappe.session.user, "Guest")
		frappe.set_user("Administrator")
		self.assertEqual(self.status(), "Paid")

	def completed_attempt(self, transaction_id: str = "20163190") -> None:
		"""A confirmed checkout of the request that recorded ``transaction_id``, its settling still to come."""
		frappe.get_doc(
			{
				"doctype": "Integration Request",
				"integration_request_service": "Helcim",
				"status": "Completed",
				"reference_doctype": "Payment Request",
				"reference_docname": self.request_name,
				"output": frappe.as_json({"transaction_id": transaction_id, "status": "APPROVED"}),
			}
		).insert(ignore_permissions=True)

	def webhook(self, event: dict[str, object], signed: bool = True) -> dict[str, bool]:
		helpers.webhook_request(self, json.dumps(event), VERIFIER if signed else None)
		return api.webhook(GATEWAY)

	def last_webhook(self) -> tuple[object, object]:
		return cast(
			"tuple[object, object]",
			frappe.db.get_value("Helcim Settings", GATEWAY, ["last_webhook_received", "last_webhook_type"]),
		)

	def test_the_webhook_refuses_a_bad_signature(self) -> None:
		frappe.db.set_value(
			"Helcim Settings", GATEWAY, {"last_webhook_received": None, "last_webhook_type": None}
		)
		with self.assertRaises(frappe.PermissionError):
			self.webhook({"type": "cardTransaction", "id": "20163190"}, signed=False)
		self.assertEqual(self.last_webhook(), (None, None))

	def test_the_webhook_ignores_other_events(self) -> None:
		self.assertEqual(self.webhook({"type": "terminalCancel", "id": "1"}), {"ok": True})
		received, kind = self.last_webhook()
		self.assertEqual(kind, "terminalCancel")
		self.assertIsNotNone(received)
		self.assertEqual(self.webhook({"id": "1"}), {"ok": True})
		self.assertEqual(self.last_webhook()[1], "")
		self.assertEqual(self.webhook({"type": "cardTransaction"}), {"ok": True})

	def test_the_webhook_settles_a_confirmed_transaction_once(self) -> None:
		self.completed_attempt()
		self.assertEqual(self.webhook({"type": "cardTransaction", "id": "20163190"}), {"ok": True})
		self.assertEqual(self.status(), "Paid")
		self.assertEqual(self.webhook({"type": "cardTransaction", "id": "20163190"}), {"ok": True})
		self.assertEqual(self.paid_to(), [(BANK, 30)])

	def test_the_webhook_knows_a_saved_cards_charge(self) -> None:
		cards.keep_charge("28888888", "charge-1")
		with mock.patch.object(frappe, "log_error") as logged:
			self.assertEqual(self.webhook({"type": "cardTransaction", "id": "28888888"}), {"ok": True})
		logged.assert_not_called()

	def test_the_webhook_knows_what_the_terminal_declined(self) -> None:
		declined = mock.patch.object(helcim_client, "card_transaction", return_value={"status": "DECLINED"})
		with declined, mock.patch.object(frappe, "log_error") as logged:
			self.assertEqual(self.webhook({"type": "cardTransaction", "id": "27777777"}), {"ok": True})
		logged.assert_not_called()

	def test_the_webhook_logs_a_transaction_no_checkout_confirmed(self) -> None:
		# An id no other test records: confirm_payment commits, so other tests' attempts outlive their rollback.
		self.completed_attempt("20163000")
		with mock.patch.object(helcim_client, "transport", unreachable):
			self.assertEqual(self.webhook({"type": "cardTransaction", "id": "29999999"}), {"ok": True})
		self.assertEqual(self.status(), "Requested")
		self.assertTrue(frappe.db.exists("Error Log", {"method": "Unmatched Helcim transaction"}))

	def test_a_refund_returns_the_transaction_that_paid(self) -> None:
		self.started()
		api.confirm_payment(self.request_name, TOKEN, success())
		self.helcim("refund")
		self.assertEqual(
			api.refund(self.request_name), {"refund_transaction_id": 20163191, "status": "APPROVED"}
		)
		self.replay.assert_done()
		comments = frappe.get_all("Comment", filters={"comment_type": "Info"}, pluck="content")
		self.assertIn("Refund transaction 20163191: APPROVED", comments)

	def test_refunding_a_request_helcim_never_paid_is_refused(self) -> None:
		with self.assertRaises(frappe.ValidationError):
			api.refund(self.request_name)

	def test_only_an_accounts_manager_may_refund(self) -> None:
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			api.refund(self.request_name)

	def test_a_card_transaction_is_looked_up_by_its_id(self) -> None:
		self.helcim("card_transaction")
		result = helcim_client.card_transaction("test-token", "20163190")
		self.replay.assert_done()
		self.assertEqual((result["transactionId"], result["status"]), (20163190, "APPROVED"))

	def test_the_checkout_page_shows_the_requests_own_amount(self) -> None:
		context = helpers.page_context(
			self,
			checkout_page,
			reference_doctype="Payment Request",
			reference_docname=self.request_name,
			amount="0.01",
		)
		self.assertEqual(context.payment_request, self.request_name)
		self.assertEqual(context.title, COMPANY)
		self.assertEqual(context.amount, fmt_money(30, currency="USD"))
		self.assertEqual(context.pay_js_url, helcim_client.PAY_JS_URL)

	def test_an_incomplete_payment_link_goes_to_a_message(self) -> None:
		with self.assertRaises(frappe.Redirect):
			helpers.page_context(self, checkout_page, reference_docname=self.request_name)
		self.assertTrue(frappe.local.flags.redirect_location.startswith("/message?id="))
