# frappe-payment-helcim

Helcim payment gateway for Frappe v16 / ERPNext Payment Requests: invoice payment links (Payment
Requests from Sales Invoices) and webshop checkout (frappe-webshop fork stores pick their gateway
account per store).

- **Helcim Settings**: one per Helcim account (use a Helcim test account until go-live). Saving it registers the Payment Gateway `Helcim-<gateway name>`.
- **Checkout** (`/helcim_checkout`): the server opens a HelcimPay.js session for the Payment Request's own amount, and Helcim's modal takes the card, so card data never reaches the server. The signed response is verified (hash, APPROVED, amount, currency) before the request is settled with a Payment Entry.
- **Webhook**: `/api/method/payment_helcim.api.webhook?gateway=<gateway name>` (`cardTransaction`). Signature-checked; it settles a confirmed checkout whose browser never reported back, and logs unmatched transactions for reconciliation.
- **Refund**: `payment_helcim.api.refund` (Accounts Manager), for transactions in a closed batch; same-day ones are reversed in Helcim. The return Payment Entry stays a manual accounting step.

Credentials (API token, webhook verifier token) are written by the deploy pipeline from OpenBao;
never enter them by hand or commit them.

License: AGPL-3.0-or-later. Portions are adapted from frappe/payments (MIT); see NOTICE.
