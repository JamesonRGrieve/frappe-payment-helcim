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

## Rules

- Secrets only in `Helcim Settings` Password fields, written by the pipeline from OpenBao.
- Go-live gate: a test-account payment + refund round-trip end to end (webshop checkout and an invoice payment link) before any store or invoice flow is enabled.

## Testing

`bench --site <site> run-tests --app payment_helcim`. These are unit tests plus DocType tests on the real test DB; the initialize/confirm/refund path is proven against a Helcim test account, not mocked.
