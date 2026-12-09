# SPDX-License-Identifier: AGPL-3.0-or-later
"""Writes the recorded Helcim exchanges the tests replay (payment_helcim/tests/fixtures/*.json).

Helcim publishes no downloadable API definition, so nothing here is validated against a schema. Each exchange
follows the reference page named in its fixture's ``source`` (devdocs.helcim.com, read 2026-12-09): request
bodies use the documented fields, and responses use only fields from the page's "Payment Response" schema, or
``{"errors": [...]}`` for its "Failed" response. The pages give no example values and no status code for a
failure, so the values and the 400 are this file's choices. Until the test-account run, two things are
unverified: the ``type`` Helcim reports on a capture and on a refund, and the HTTP status of a failure.

usage: python3 -m tools.gen_fixtures [--check]"""

import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "payment_helcim" / "tests" / "fixtures"
REFERENCE = "https://devdocs.helcim.com/reference/"
CHECKED = "2026-12-09"
SERVER_IP = "127.0.0.1"
FIXTURES = {}


def write(name, description, page, exchanges):
	"""Records fixture ``name``; ``main`` writes (or, with --check, compares) them all."""
	fixture = {
		"description": description,
		"source": f"{REFERENCE}{page}, checked {CHECKED}",
		"exchanges": exchanges,
	}
	FIXTURES[f"{name}.json"] = json.dumps(fixture, indent=1) + "\n"


def transaction(transaction_id, kind, amount, currency, status="APPROVED"):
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


def initialize(kind, amount, currency, token, secret):
	return {
		"method": "POST",
		"path": "/helcim-pay/initialize",
		"request": {"paymentType": kind, "amount": amount, "currency": currency},
		"response": {"checkoutToken": token, "secretToken": secret},
	}


write(
	"initialize_purchase",
	"A HelcimPay.js purchase session for a 30.00 USD Payment Request.",
	"checkout-init.md",
	[initialize("purchase", 30.0, "USD", "checkout-token-pr", "secret-token-pr")],
)
write(
	"initialize_preauth",
	"A HelcimPay.js preauthorisation session for a 50.00 CAD auction hold.",
	"checkout-init.md",
	[initialize("preauth", 50.0, "CAD", "checkout-token-hold", "secret-token-hold")],
)
write(
	"initialize_refused",
	"Helcim refuses to start a session (an account not set up for the currency, say).",
	"checkout-init.md",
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
	"capture.md",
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
	"reverse.md",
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
	"refund.md",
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
	"getcardtransaction.md",
	[
		{
			"method": "GET",
			"path": "/card-transactions/20163190",
			"request": None,
			"response": transaction(20163190, "purchase", 30.0, "USD"),
		}
	],
)


def check():
	"""The fixture files that differ from what this script writes, or are missing."""
	return [name for name, text in FIXTURES.items() if not (OUT / name).is_file() or read(name) != text]


def read(name):
	return (OUT / name).read_text()


def main(argv):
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
