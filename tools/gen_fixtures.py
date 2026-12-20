# SPDX-License-Identifier: AGPL-3.0-or-later
"""Writes the recorded Helcim exchanges the tests replay (payment_helcim/tests/fixtures/*.json).

Each fixture's ``source`` names the Helcim API definition it is validated against (tools.validate_fixtures):
the OpenAPI definition embedded in a devdocs.helcim.com reference page, extracted and pinned by sha256 in
tools/helcim_api. The definitions give no example values and no status code for a failure (only a ``default``
response, ``{"errors": [...]}``), so the values and the 400 are this file's choices. Until the test-account
run, two things are unverified: the ``type`` Helcim reports on a capture and on a refund, and the HTTP status
of a failure.

usage: python3 -m tools.gen_fixtures [--check]"""

import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "payment_helcim" / "tests" / "fixtures"
SERVER_IP = "127.0.0.1"
FIXTURES: dict[str, str] = {}

type Json = dict[str, object]


def write(name: str, description: str, page: str, exchanges: list[Json]) -> None:
	"""Records fixture ``name``; ``main`` writes (or, with --check, compares) them all."""
	fixture = {
		"description": description,
		"source": f"tools/helcim_api/{page}.json, pinned in tools/helcim_api/pins.json",
		"exchanges": exchanges,
	}
	FIXTURES[f"{name}.json"] = json.dumps(fixture, indent=1) + "\n"


def transaction(
	transaction_id: int, kind: str, amount: float, currency: str, status: str = "APPROVED"
) -> Json:
	"""A "Payment Response": the transaction Helcim returns from capture, reverse, refund and lookup."""
	return {
		"transactionId": transaction_id,
		"cardBatchId": 3101,
		"dateCreated": "2026-12-09 12:00:00",
		"status": status,
		"user": "Helcim System",
		"type": kind,
		"amount": amount,
		"currency": currency,
		"avsResponse": "X",
		"cvvResponse": "M",
		"cardType": "VI",
		"approvalCode": "T5E3ST",
		"cardToken": "27f2a0a5c2d0e3a1b6a8e9",
		"cardNumber": "4242424242",
		"cardHolderName": "Test Buyer",
		"customerCode": "CST1000",
		"invoiceNumber": "",
		"warning": "",
	}


def initialize(kind: str, amount: float, currency: str, token: str, secret: str) -> Json:
	return {
		"method": "POST",
		"path": "/helcim-pay/initialize",
		"request": {"paymentType": kind, "amount": amount, "currency": currency},
		"response": {"checkoutToken": token, "secretToken": secret},
	}


write(
	"initialize_purchase",
	"A HelcimPay.js purchase session for a 30.00 USD Payment Request.",
	"checkout-init",
	[initialize("purchase", 30.0, "USD", "checkout-token-pr", "secret-token-pr")],
)
write(
	"initialize_preauth",
	"A HelcimPay.js preauthorisation session for a 50.00 CAD auction hold.",
	"checkout-init",
	[initialize("preauth", 50.0, "CAD", "checkout-token-hold", "secret-token-hold")],
)
write(
	"initialize_refused",
	"Helcim refuses to start a session (an account not set up for the currency, say).",
	"checkout-init",
	[
		{
			**initialize("purchase", 30.0, "USD", "", ""),
			"status": 400,
			"response": {"errors": ["Merchant account cannot process USD"]},
		}
	],
)
write(
	"capture",
	"A 50.00 CAD preauthorisation captured for 41.00.",
	"capture",
	[
		{
			"method": "POST",
			"path": "/payment/capture",
			"request": {"preAuthTransactionId": 20163175, "amount": 41.0, "ipAddress": SERVER_IP},
			"response": transaction(20163180, "purchase", 41.0, "CAD"),
		}
	],
)
write(
	"reverse",
	"An uncaptured preauthorisation reversed.",
	"reverse",
	[
		{
			"method": "POST",
			"path": "/payment/reverse",
			"request": {"cardTransactionId": 20163175, "ipAddress": SERVER_IP},
			"response": transaction(20163181, "preauth", 50.0, "CAD"),
		}
	],
)
write(
	"refund",
	"A 30.00 USD purchase refunded in full.",
	"refund",
	[
		{
			"method": "POST",
			"path": "/payment/refund",
			"request": {"originalTransactionId": 20163190, "amount": 30.0, "ipAddress": SERVER_IP},
			"response": transaction(20163191, "purchase", 30.0, "USD"),
		}
	],
)
write(
	"card_transaction",
	"A card transaction looked up by its id.",
	"getcardtransaction",
	[
		{
			"method": "GET",
			"path": "/card-transactions/20163190",
			"request": None,
			"response": transaction(20163190, "purchase", 30.0, "USD"),
		}
	],
)


# Saved cards: a card kept, charged under its own invoice number, and deleted.
CUSTOMER, CARD_TOKEN, CHARGE = "CST1000", "27f2a0a5c2d0e3a1b6a8e9", "charge-1"


def get(path: str, response: object) -> Json:
	return {"method": "GET", "path": path, "request": None, "response": response}


def failed(exchange: Json, status: int, message: str) -> Json:
	return {**exchange, "status": status, "response": {"errors": [message]}}


def found_charges(*transactions: Json) -> Json:
	return get(f"/card-transactions?invoiceNumber={CHARGE}", list(transactions))


def charged(transaction_id: int, status: str) -> Json:
	return {**transaction(transaction_id, "purchase", 42.0, "CAD", status), "invoiceNumber": CHARGE}


def charge(response: Json) -> Json:
	return {
		"method": "POST",
		"path": "/payment/purchase",
		"request": {
			"ipAddress": SERVER_IP,
			"currency": "CAD",
			"amount": 42.0,
			"customerCode": CUSTOMER,
			"invoice": {
				"invoiceNumber": CHARGE,
				"lineItems": [{"description": "December dues", "quantity": 1, "price": 42.0}],
			},
			"cardData": {"cardToken": CARD_TOKEN},
		},
		"response": response,
	}


CUSTOMERS = get(
	f"/customers?customerCode={CUSTOMER}",
	[
		{"id": 76, "customerCode": "CST10001"},
		{"id": 77, "customerCode": CUSTOMER, "contactName": "Robin Buyer"},
	],
)
CARDS_PATH = f"/customers/77/cards?cardToken={CARD_TOKEN}"
KEPT_CARD: Json = {"id": 9, "cardToken": CARD_TOKEN, "cardF6L4": "4242424242", "cardExpiry": "0228"}
write(
	"card_session",
	"A HelcimPay.js session that keeps a card without charging it.",
	"checkout-init",
	[
		{
			"method": "POST",
			"path": "/helcim-pay/initialize",
			"request": {
				"paymentType": "verify",
				"amount": 0,
				"currency": "CAD",
				"customerRequest": {"contactName": "Robin Buyer"},
			},
			"response": {"checkoutToken": "checkout-token-card", "secretToken": "secret-token-card"},
		}
	],
)
write(
	"card_kept",
	"Helcim's record of a kept card, with its expiry.",
	"getcustomercards",
	[CUSTOMERS, get(CARDS_PATH, [{**KEPT_CARD, "id": 8, "cardToken": "another"}, KEPT_CARD])],
)
write("card_gone", "A card Helcim no longer keeps.", "getcustomercards", [CUSTOMERS, get(CARDS_PATH, [])])
write(
	"card_deleted",
	"A kept card deleted.",
	"deletecustomercard",
	[
		CUSTOMERS,
		get(CARDS_PATH, [KEPT_CARD]),
		{
			"method": "DELETE",
			"path": "/customers/77/cards/9",
			"request": None,
			"status": 204,
			"response": None,
		},
	],
)
write(
	"card_charged",
	"A saved card charged: nothing under its invoice number yet, so it is charged.",
	"purchase",
	[found_charges(), charge(charged(501, "APPROVED"))],
)
write(
	"card_charged_before",
	"Helcim already took this charge, after a try it declined.",
	"getcardtransactions",
	[found_charges(charged(500, "DECLINED"), charged(501, "APPROVED"))],
)
write(
	"card_declined",
	"A saved card declined, as a transaction.",
	"purchase",
	[found_charges(), charge(charged(502, "DECLINED"))],
)
write(
	"card_declined_error",
	"A saved card declined, as an error.",
	"purchase",
	[found_charges(), failed(charge({}), 400, "Transaction Declined: DECLINED")],
)
write(
	"card_unsettled",
	"Helcim fails without saying whether the card was charged.",
	"purchase",
	[found_charges(), failed(charge({}), 500, "Internal error")],
)
write(
	"card_charge_refused",
	"Helcim won't take the request itself.",
	"purchase",
	[found_charges(), failed(charge({}), 400, "Invalid currency")],
)
write(
	"connection_test",
	"Helcim answers the Settings' connection test (the definition's own 200 example).",
	"connectiontest",
	[
		{
			"method": "GET",
			"path": "/connection-test",
			"request": None,
			"response": {"message": "Connection Successful"},
		}
	],
)
write(
	"connection_test_refused",
	"Helcim refuses the connection test (the definition's own 400 example).",
	"connectiontest",
	[
		{
			"method": "GET",
			"path": "/connection-test",
			"request": None,
			"status": 400,
			"response": {"errors": "invalid businessId"},
		}
	],
)


def check() -> list[str]:
	"""The fixture files that differ from what this script writes, or are missing."""
	return [name for name, text in FIXTURES.items() if not (OUT / name).is_file() or read(name) != text]


def read(name: str) -> str:
	return (OUT / name).read_text()


def main(argv: list[str]) -> int:
	if "--check" in argv:
		stale = check()
		names = f": {', '.join(stale)}" if stale else ""
		print(f"{len(FIXTURES)} fixtures, {len(stale)} out of step{names}")
		return 1 if stale else 0
	OUT.mkdir(parents=True, exist_ok=True)
	for name, text in FIXTURES.items():
		(OUT / name).write_text(text)
	return 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
