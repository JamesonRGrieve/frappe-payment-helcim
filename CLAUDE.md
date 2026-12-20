# frappe-payment-helcim — Agent Operating Guide

AGPL-3.0-or-later Frappe v16 app: a Helcim Payment Gateway (HelcimPay.js) for ERPNext Payment
Requests: Sales Invoice payment links and frappe-webshop checkout. Requires `payments` and `erpnext`.
Deliberately separate from frappe-payment-square (operator decision); any shared logic is
duplicated thinly rather than extracted into a third repo.

## Flow

1. Payment Request → `HelcimSettings.get_payment_url` → `/helcim_checkout?reference_doctype=Payment Request&reference_docname=<PR>`.
2. Pay button → `api.start_checkout` → Helcim `POST /v2/helcim-pay/initialize` with the **Payment Request's** `grand_total`/`currency`. The `checkoutToken` goes to the browser. The `secretToken` stays in the Redis cache (`payment_helcim:session:<token>`, 60 min, never in the DB). An Integration Request (service `Helcim`, Queued) is recorded.
3. `appendHelcimPayIframe(checkoutToken)`; on `SUCCESS` the page posts the eventMessage to `api.confirm_payment`.
4. `HelcimSettings.confirm` checks sha256(compact ASCII-escaped JSON of the transaction data + secretToken) == hash, `status == APPROVED`, amount and currency == the PR. Then IR → Completed with `transaction_id`, and `api.settle`:
   - runs `on_payment_authorized`;
   - if the PR is still unpaid, calls `set_as_paid()` as Administrator → Payment Entry.
5. Webhook `cardTransaction`: signature = base64(HMAC-SHA256(base64decode(verifier token), "id.timestamp.body")) vs the `webhook-signature` entries. It settles only a transaction already recorded by a confirmed checkout; others are logged as "Unmatched Helcim transaction".
   HelcimPay's `invoiceNumber` links an existing Helcim invoice, so the PR name is not sent to Helcim. Revisit the matching against the test account.

## Auction holds (frappe-auction's Authorize at Bid)

`Helcim Settings` implements frappe-auction's hold contract (`max_hold_days`, `get_hold_url`, `release_hold`,
`capture_hold`; see frappe-auction's `auction/holds.py`).

1. `get_hold_url(**request)` records an Integration Request (service `Helcim Hold`, Queued) with the amount,
   currency, payer, the document it is for and the callbacks; returns `/helcim_hold?request=<IR>`.
2. The page (payer only) → `api.start_hold` → HelcimPay.js initialize with `paymentType: "preauth"` for the
   **request's** amount; the secret token is cached as for checkout.
3. On SUCCESS → `api.confirm_hold` → `holds.confirm`: hash, `APPROVED`, `type == preauth`, amount and currency must
   match the request. Then IR Authorized and `on_authorized(docname, transactionId)`; otherwise IR Failed and
   `on_failed(docname, reason)`.
4. `capture_hold` → `POST /v2/payment/capture` `{preAuthTransactionId, amount, ipAddress}` (at most the preauth);
   `release_hold` → `POST /v2/payment/reverse` `{cardTransactionId, ipAddress}`. Both carry an idempotency key.
   Helcim captures a preauth within 7 days; `HOLD_DAYS` is 6.

## Saved cards

The contract every Zephyrex gateway implements (`payment_helcim/cards.py`; App Map, Zephyrex SOP page 37680):

1. `get_card_url(**request)` records an Integration Request (service `Helcim Card`) and returns
   `/helcim_card?request=<IR>&key=<secret>`. Guests may use it: the key is the permission, a link lasts 7 days and
   ends after 10 opened windows. `api.start_card` → HelcimPay.js initialize with `paymentType: "verify"`, amount 0;
   `api.confirm_card` checks Helcim's signed answer, then `on_saved(docname, {reference, brand, last_four, expires_on})`.
2. `charge_card(...)` → `paid`, `declined` or `unknown`. Helcim drops an idempotency key after 5 minutes, so the
   charge's reference is its Helcim invoice number and `GET /card-transactions?invoiceNumber=` comes first.
   A charge taken is kept as an Integration Request (service `Helcim Card Charge`, `request_id` the transaction), so
   the webhook knows it.
3. `forget_card`: the customer's card deleted.

UNVERIFIED until the test-account run: the `verify` answer's fields, how a refused card is worded, and that a purchase
makes the invoice with the number given. Check save, charge, decline, expire, forget, refund, a repeated reference.

## Card terminals

The contract every Zephyrex gateway implements on its settings (`payment_helcim/terminals.py`; App Map, Zephyrex SOP page
37680): `start_terminal_payment`, `start_terminal_refund`, `check_terminal_payment`, `cancel_terminal_payment`,
`refund_charge`. One `charge_reference` never runs twice; after `unknown`, ask again with the same one.

- `till.py` is the till behind it, the same file in every gateway but for its imports and names: each request is an
  Integration Request (service `Helcim Terminal`), committed before Helcim is asked. `public/js/till.js` is the button on
  POS and Sales Invoices, `public/js/pos_till.js` the one on ERPNext's point of sale. Change one gateway's and change all.
- A `Helcim Terminal` row with a POS Profile makes the terminal's approval mandatory at that till.
- Helcim only accepts a request. A payment is then found by its invoice number, a debit refund as a new refund of the same
  card and amount. The webhook's `terminalCancel` tells a cancellation; Helcim has no way to cancel from here.
- Credit cards are refunded without the card. In an open batch Helcim refuses, so a whole payment is reversed.

UNVERIFIED until it runs on a real terminal: a payment, a decline, a cancel on the terminal (and what
`terminalCancel` holds for a refund), an Interac payment and refund, a same-day refund, whether Helcim answers 400 for
a refund in an open batch, and a lost connection.

## Rules

- Secrets only in `Helcim Settings` Password fields, written by the pipeline from OpenBao.
- Go-live gate: a test-account payment + refund round-trip end to end (webshop checkout and an invoice payment link) before any store or invoice flow is enabled; and before any auction uses Helcim holds, a preauth captured for less, one reversed, and what Helcim returns in a preauth's HelcimPay.js SUCCESS data (the `type` field is assumed from the Payment API's response schema).

## Testing

`bench --site <site> run-tests --app payment_helcim`: unit tests plus checkout and hold tests on the real ERPNext test DB, with Helcim replaced by `tests/replay.py` serving `tests/fixtures/*.json` through `helcim_client.transport` (the only HTTP call). The fixtures are written by `python3 -m tools.gen_fixtures`; the pure suite in `tests/` (tools/ci.sh's `PURE_TESTS`) fails if a committed one is out of step with it, and runs `tools.validate_fixtures`, which validates every recorded request and response against Helcim's API definitions. Helcim publishes no downloadable document: each devdocs.helcim.com reference page embeds its operation's OpenAPI 3.0 definition, which `--refresh` (by hand only, never in CI) extracts into `tools/helcim_api/` with each page's URL, page and definition sha256 and the date checked in `pins.json`. CI reads only those committed bytes. The gate is `tools/ci.sh`, frappe-new-home-warranty 6f47456's verbatim with only its knobs set (SOP 37934: 100% line and branch coverage), run by `.forgejo/workflows/ci.yml` and, while iterating, by `tools/runner-ci.sh` on a build runner. Never on the desktop.

UNVERIFIED until the test-account run: the `type` Helcim reports on a capture and a refund, and the HTTP status of a failed call (the reference documents only the `{"errors": [...]}` body).
