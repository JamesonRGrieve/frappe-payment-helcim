# SPDX-License-Identifier: AGPL-3.0-or-later
"""Helcim API client for HelcimPay.js: checkout-session initialisation, the transaction-response hash
check, the webhook signature check, card-transaction lookup and refunds. Request shapes follow
devdocs.helcim.com (HelcimPay.js initialize/validate, Payment API refund, Webhooks)."""

import base64
import hashlib
import hmac
import json
from decimal import ROUND_HALF_UP, Decimal

import requests

API_BASE = "https://api.helcim.com/v2"
PAY_JS_URL = "https://secure.helcim.app/helcim-pay/services/start.js"
REQUEST_TIMEOUT_SECONDS = 30
IDEMPOTENCY_KEY_LENGTH = 32  # Helcim accepts 25-36 characters
APPROVED = "APPROVED"
PURCHASE = "purchase"
PREAUTH = "preauth"
# frappe-auction holds: Helcim captures a preauthorisation within 7 days of it; a day is left for settling.
HOLD_DAYS = 6


class HelcimError(Exception):
	"""A Helcim API call failed; ``detail`` is Helcim's error payload (safe to log, never shown to buyers)."""

	def __init__(self, message, detail=None):
		super().__init__(message)
		self.detail = detail


def money(amount):
	"""``amount`` as Helcim's decimal major-unit value (2 places)."""
	value = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
	if value <= 0:
		raise ValueError(f"amount must be positive, got {amount}")
	return float(value)


def idempotency_key(*parts):
	"""A stable key from ``parts``: retrying the same operation reuses it, so Helcim acts once."""
	return hashlib.sha256("\x1f".join(str(p) for p in parts).encode()).hexdigest()[:IDEMPOTENCY_KEY_LENGTH]


def initialize_body(amount, currency, payment_type=PURCHASE):
	return {"paymentType": payment_type, "amount": money(amount), "currency": currency.upper()}


def response_hash(data, secret_token):
	"""Helcim's HelcimPay.js response hash: sha256(compact JSON of the transaction data + secretToken),
	non-ASCII escaped as \\uXXXX (devdocs.helcim.com "Validate a HelcimPay.js Payment", Python example)."""
	encoded = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
	return hashlib.sha256((encoded + secret_token).encode()).hexdigest()


def is_valid_response(data, received_hash, secret_token):
	if not (secret_token and received_hash and isinstance(data, dict)):
		return False
	return hmac.compare_digest(response_hash(data, secret_token), str(received_hash))


def is_valid_webhook(verifier_token, webhook_id, timestamp, raw_body, signature_header):
	"""Helcim webhook check: base64(HMAC-SHA256(base64decode(verifier token), "id.timestamp.body")) must
	equal one of the space-separated ``v1,<signature>`` entries in the webhook-signature header."""
	if not (verifier_token and webhook_id and timestamp and signature_header):
		return False
	try:
		key = base64.b64decode(verifier_token)
	except ValueError:
		return False
	signed = f"{webhook_id}.{timestamp}.{raw_body}".encode()
	expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()).decode()
	candidates = [entry.split(",", 1)[-1] for entry in signature_header.split()]
	return any(hmac.compare_digest(expected, candidate) for candidate in candidates)


def capture_body(transaction_id, amount, ip_address):
	"""Capture of a preauthorisation, for at most its amount (devdocs.helcim.com reference "capture")."""
	return {"preAuthTransactionId": int(transaction_id), "amount": money(amount), "ipAddress": ip_address}


def reverse_body(transaction_id, ip_address):
	"""Reversal of an uncaptured transaction (devdocs.helcim.com reference "reverse")."""
	return {"cardTransactionId": int(transaction_id), "ipAddress": ip_address}


def refund_body(transaction_id, amount, ip_address):
	return {"originalTransactionId": int(transaction_id), "amount": money(amount), "ipAddress": ip_address}


# The HTTP transport (``requests.request``'s signature). Tests replace it with a replay of recorded exchanges
# (tests/replay.py); nothing else may.
transport = requests.request


def _request(method, api_token, path, body=None, idempotency=None):
	headers = {"api-token": api_token, "accept": "application/json", "content-type": "application/json"}
	if idempotency:
		headers["idempotency-key"] = idempotency
	response = transport(method, API_BASE + path, json=body, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
	data = response.json() if response.content else {}
	if response.status_code >= 400 or (isinstance(data, dict) and data.get("errors")):
		raise HelcimError(f"Helcim {path} failed with HTTP {response.status_code}", data)
	return data


def initialize(api_token, amount, currency, payment_type=PURCHASE):
	"""Start a HelcimPay.js session → {"checkoutToken", "secretToken"} (valid 60 minutes)."""
	return _request(
		"POST", api_token, "/helcim-pay/initialize", initialize_body(amount, currency, payment_type)
	)


def capture(api_token, transaction_id, amount, ip_address):
	return _request(
		"POST",
		api_token,
		"/payment/capture",
		capture_body(transaction_id, amount, ip_address),
		idempotency=idempotency_key("capture", transaction_id, amount),
	)


def reverse(api_token, transaction_id, ip_address):
	return _request(
		"POST",
		api_token,
		"/payment/reverse",
		reverse_body(transaction_id, ip_address),
		idempotency=idempotency_key("reverse", transaction_id),
	)


def connection_test(api_token):
	"""Helcim's read-only connectivity check: raises HelcimError if the token is refused."""
	return _request("GET", api_token, "/connection-test")


def card_transaction(api_token, transaction_id):
	return _request("GET", api_token, f"/card-transactions/{int(transaction_id)}")


def refund(api_token, transaction_id, amount, ip_address):
	return _request(
		"POST",
		api_token,
		"/payment/refund",
		refund_body(transaction_id, amount, ip_address),
		idempotency=idempotency_key("refund", transaction_id, amount),
	)
