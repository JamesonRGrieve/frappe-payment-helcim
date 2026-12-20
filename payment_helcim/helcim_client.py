# SPDX-License-Identifier: AGPL-3.0-or-later
"""Helcim API client for HelcimPay.js: checkout-session initialisation, the transaction-response hash
check, the webhook signature check, card-transaction lookup and refunds. Request shapes follow
devdocs.helcim.com (HelcimPay.js initialize/validate, Payment API refund, Webhooks)."""

import base64
import hashlib
import hmac
import json
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol, Required, TypedDict, cast
from urllib.parse import urlencode

import requests

API_BASE = "https://api.helcim.com/v2"
PAY_JS_URL = "https://secure.helcim.app/helcim-pay/services/start.js"
REQUEST_TIMEOUT_SECONDS = 30
IDEMPOTENCY_KEY_LENGTH = 32  # Helcim accepts 25-36 characters
APPROVED = "APPROVED"
PURCHASE = "purchase"
PREAUTH = "preauth"
VERIFY = "verify"
DECLINED = "DECLINED"
CONFLICT, TOO_MANY_REQUESTS, SERVER_ERROR = 409, 429, 500
# frappe-auction holds: Helcim captures a preauthorisation within 7 days of it; a day is left for settling.
HOLD_DAYS = 6

# A decoded Helcim JSON object.
type Json = dict[str, object]
# An amount as ERPNext hands it over (a Currency field's float, a Decimal, or text).
type Amount = Decimal | float | int | str


class Transaction(TypedDict, total=False):
	"""The keys read of a HelcimPay.js transaction (the ``data`` of a SUCCESS eventMessage)."""

	transactionId: Required[object]
	type: str
	status: str
	amount: str | float | int
	currency: str
	cardToken: str
	cardNumber: str
	cardType: str
	customerCode: str


@dataclass(frozen=True)
class CustomerCard:
	"""A card Helcim keeps for a customer: their record ids, and the expiry as MMYY."""

	customer_id: int
	card_id: int
	expiry: str


class HelcimError(Exception):
	"""A Helcim API call failed; ``detail`` is Helcim's error payload (safe to log, never shown to buyers)."""

	def __init__(self, message: str, detail: object = None, status: int = 0) -> None:
		super().__init__(message)
		self.detail = detail
		self.status = status

	@property
	def reason(self) -> str:
		"""Helcim's ``errors`` as text: it sends a string, a list or an object."""
		errors = cast("Json", self.detail).get("errors") if isinstance(self.detail, dict) else None
		if isinstance(errors, dict):
			errors = list(cast("Json", errors).values())
		if isinstance(errors, list):
			return ", ".join(str(error) for error in cast("list[object]", errors))
		return str(errors or "")

	@property
	def is_refused_card(self) -> bool:
		"""The card was refused, so nothing was taken."""
		return DECLINED in self.reason.upper()

	@property
	def is_unsettled(self) -> bool:
		"""Helcim failed, was too busy, or has the same request in hand: it may or may not have been carried out."""
		return self.status in (CONFLICT, TOO_MANY_REQUESTS) or self.status >= SERVER_ERROR


def money(amount: Amount) -> float:
	"""``amount`` as Helcim's decimal major-unit value (2 places)."""
	value = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
	if value <= 0:
		raise ValueError(f"amount must be positive, got {amount}")
	return float(value)


def idempotency_key(*parts: object) -> str:
	"""A stable key from ``parts``: retrying the same operation reuses it, so Helcim acts once."""
	return hashlib.sha256("\x1f".join(str(p) for p in parts).encode()).hexdigest()[:IDEMPOTENCY_KEY_LENGTH]


def initialize_body(amount: Amount, currency: str, payment_type: str = PURCHASE) -> Json:
	return {"paymentType": payment_type, "amount": money(amount), "currency": currency.upper()}


def verify_body(currency: str, name: str) -> Json:
	"""A HelcimPay.js session that checks a card for 0.00 and keeps it under a new customer."""
	return {
		"paymentType": VERIFY,
		"amount": 0,
		"currency": currency.upper(),
		"customerRequest": {"contactName": name},
	}


def saved_card_body(
	customer_code: str,
	card_token: str,
	amount: Amount,
	currency: str,
	charge_reference: str,
	description: str,
	ip_address: str,
) -> Json:
	"""A purchase on a saved card, on a new Helcim invoice numbered ``charge_reference`` so it can be found again."""
	line: Json = {"description": description or charge_reference, "quantity": 1, "price": money(amount)}
	return {
		"ipAddress": ip_address,
		"currency": currency.upper(),
		"amount": money(amount),
		"customerCode": customer_code,
		"invoice": {"invoiceNumber": charge_reference, "lineItems": [line]},
		"cardData": {"cardToken": card_token},
	}


def response_hash(data: Mapping[str, object], secret_token: str) -> str:
	"""Helcim's HelcimPay.js response hash: sha256(compact JSON of the transaction data + secretToken),
	non-ASCII escaped as \\uXXXX (devdocs.helcim.com "Validate a HelcimPay.js Payment", Python example)."""
	encoded = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
	return hashlib.sha256((encoded + secret_token).encode()).hexdigest()


def is_valid_response(data: object, received_hash: object, secret_token: str | None) -> bool:
	if not (secret_token and received_hash and isinstance(data, dict)):
		return False
	return hmac.compare_digest(response_hash(cast("Json", data), secret_token), str(received_hash))


def is_valid_webhook(
	verifier_token: str | None,
	webhook_id: str | None,
	timestamp: str | None,
	raw_body: str,
	signature_header: str | None,
) -> bool:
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


def capture_body(transaction_id: int | str, amount: Amount, ip_address: str) -> Json:
	"""Capture of a preauthorisation, for at most its amount (devdocs.helcim.com reference "capture")."""
	return {"preAuthTransactionId": int(transaction_id), "amount": money(amount), "ipAddress": ip_address}


def reverse_body(transaction_id: int | str, ip_address: str) -> Json:
	"""Reversal of an uncaptured transaction (devdocs.helcim.com reference "reverse")."""
	return {"cardTransactionId": int(transaction_id), "ipAddress": ip_address}


def refund_body(transaction_id: int | str, amount: Amount, ip_address: str) -> Json:
	return {"originalTransactionId": int(transaction_id), "amount": money(amount), "ipAddress": ip_address}


class Response(Protocol):
	"""What this module reads of an HTTP response (a ``requests.Response`` or a recorded one)."""

	status_code: int

	@property
	def content(self) -> bytes: ...

	def json(self) -> object: ...


class Transport(Protocol):
	"""The part of ``requests.request``'s signature this module uses."""

	def __call__(
		self,
		method: str,
		url: str,
		*,
		json: Json | None = None,
		headers: dict[str, str] | None = None,
		timeout: float | None = None,
	) -> Response: ...


# The HTTP transport. Tests replace it with a replay of recorded exchanges (tests/replay.py); nothing else
# may.
transport: Transport = requests.request


def _has_errors(data: object) -> bool:
	return isinstance(data, dict) and bool(cast("Json", data).get("errors"))


def _send(
	method: str, api_token: str, path: str, body: Json | None = None, idempotency: str | None = None
) -> object:
	headers = {"api-token": api_token, "accept": "application/json", "content-type": "application/json"}
	if idempotency:
		headers["idempotency-key"] = idempotency
	response = transport(method, API_BASE + path, json=body, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
	data: object = response.json() if response.content else {}
	if response.status_code >= 400 or _has_errors(data):
		raise HelcimError(
			f"Helcim {path} failed with HTTP {response.status_code}", data, response.status_code
		)
	return data


def _request(
	method: str, api_token: str, path: str, body: Json | None = None, idempotency: str | None = None
) -> Json:
	return cast("Json", _send(method, api_token, path, body, idempotency))


def _list(api_token: str, path: str, **query: str) -> list[Json]:
	"""The objects a listing answers with."""
	found = _send("GET", api_token, f"{path}?{urlencode(query)}")
	items = cast("list[object]", found) if isinstance(found, list) else []
	return [cast("Json", item) for item in items if isinstance(item, dict)]


def initialize(api_token: str, amount: Amount, currency: str, payment_type: str = PURCHASE) -> Json:
	"""Start a HelcimPay.js session → {"checkoutToken", "secretToken"} (valid 60 minutes)."""
	return _request(
		"POST", api_token, "/helcim-pay/initialize", initialize_body(amount, currency, payment_type)
	)


def capture(api_token: str, transaction_id: int | str, amount: Amount, ip_address: str) -> Json:
	return _request(
		"POST",
		api_token,
		"/payment/capture",
		capture_body(transaction_id, amount, ip_address),
		idempotency=idempotency_key("capture", transaction_id, amount),
	)


def reverse(api_token: str, transaction_id: int | str, ip_address: str) -> Json:
	return _request(
		"POST",
		api_token,
		"/payment/reverse",
		reverse_body(transaction_id, ip_address),
		idempotency=idempotency_key("reverse", transaction_id),
	)


def connection_test(api_token: str) -> Json:
	"""Helcim's read-only connectivity check: raises HelcimError if the token is refused."""
	return _request("GET", api_token, "/connection-test")


def card_transaction(api_token: str, transaction_id: int | str) -> Json:
	return _request("GET", api_token, f"/card-transactions/{int(transaction_id)}")


def refund(api_token: str, transaction_id: int | str, amount: Amount, ip_address: str) -> Json:
	return _request(
		"POST",
		api_token,
		"/payment/refund",
		refund_body(transaction_id, amount, ip_address),
		idempotency=idempotency_key("refund", transaction_id, amount),
	)


def refund_once(
	api_token: str, transaction_id: int | str, amount: Amount, ip_address: str, refund_reference: str
) -> Json:
	"""A refund known by ``refund_reference``, so two equal part refunds of a payment stay two."""
	return _request(
		"POST",
		api_token,
		"/payment/refund",
		refund_body(transaction_id, amount, ip_address),
		idempotency=idempotency_key("refund once", refund_reference),
	)


def start_on_device(api_token: str, device: str, kind: str, body: Json) -> None:
	"""Puts a ``purchase`` or ``refund`` on a terminal: accepted (202) says nothing about how it ends."""
	_request("POST", api_token, f"/devices/{device}/payment/{kind}", body)


def transactions_since(api_token: str, day: str) -> list[Json]:
	return _list(api_token, "/card-transactions", dateFrom=day, limit="1000")


def initialize_card(api_token: str, currency: str, name: str) -> Json:
	"""Start a HelcimPay.js session that keeps a card → {"checkoutToken", "secretToken"}."""
	return _request("POST", api_token, "/helcim-pay/initialize", verify_body(currency, name))


def purchase(api_token: str, body: Json, charge_reference: str) -> Json:
	key = idempotency_key("saved card", charge_reference)
	return _request("POST", api_token, "/payment/purchase", body, idempotency=key)


def purchase_for_invoice(api_token: str, invoice_number: str) -> Json | None:
	"""The purchase on this invoice, an approved one before a declined one; None when there is none."""
	found = [
		item
		for item in _list(api_token, "/card-transactions", invoiceNumber=invoice_number)
		if item.get("type") == PURCHASE and item.get("invoiceNumber") == invoice_number
	]
	return next((item for item in found if item.get("status") == APPROVED), found[0] if found else None)


def customer_card(api_token: str, customer_code: str, card_token: str) -> CustomerCard | None:
	"""The card with this token on this customer; None when Helcim no longer keeps it."""
	for customer in _list(api_token, "/customers", customerCode=customer_code):
		if customer.get("customerCode") != customer_code:
			continue
		customer_id = cast("int", customer["id"])
		for card in _list(api_token, f"/customers/{customer_id}/cards", cardToken=card_token):
			if card.get("cardToken") == card_token:
				return CustomerCard(customer_id, cast("int", card["id"]), str(card.get("cardExpiry") or ""))
	return None


def delete_card(api_token: str, card: CustomerCard) -> None:
	_request("DELETE", api_token, f"/customers/{card.customer_id}/cards/{card.card_id}")
