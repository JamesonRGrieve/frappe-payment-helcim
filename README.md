# frappe-payment-helcim

Helcim payment gateway for Frappe v16 / ERPNext Payment Requests: invoice payment links (Payment
Requests from Sales Invoices) and webshop checkout (frappe-webshop fork stores pick their gateway
account per store).

- **Helcim Settings**: one per Helcim account (use a Helcim test account until go-live). Saving it registers the Payment Gateway `Helcim-<gateway name>`.
- **Checkout** (`/helcim_checkout`): the server opens a HelcimPay.js session for the Payment Request's own amount, and Helcim's modal takes the card, so card data never reaches the server. The signed response is verified (hash, APPROVED, amount, currency) before the request is settled with a Payment Entry.
- **Saved cards** (`/helcim_card`): other apps can ask a customer to save a card in Helcim's window, charge it later and forget it (`get_card_url`, `charge_card` and `forget_card` on Helcim Settings; the contract is in `payment_helcim/cards.py`). Helcim keeps the card; the site keeps only Helcim's reference, the brand, the last four digits and the expiry. Each charge gets its own Helcim invoice number, so an interrupted one is looked up and never taken twice.
- **Card terminals**: list each Helcim Smart Terminal on the Helcim Settings with its device code and the mode of payment it takes. On ERPNext's point of sale, or on a draft invoice with *Include Payment*, the cashier enters the amount beside that mode and presses **Card Terminal**: the customer pays on the terminal, and the approved amount and its reference go on the payment row. A lost connection or a second click never charges twice. Returns are refunded the same way (debit with the card, credit without it; a same-day payment is reversed whole), and an abandoned draft can be refunded with **Refund Terminal Payment**. Helcim can't cancel a terminal from here: press cancel on the terminal, and its webhook tells the till. A terminal tied to a POS Profile makes its approval mandatory at that till. Other apps can use the same methods (the contract is in `payment_helcim/terminals.py`).
- **Webhook**: `/api/method/payment_helcim.api.webhook?gateway=<gateway name>` (`cardTransaction` and `terminalCancel`). Signature-checked; it settles a confirmed checkout whose browser never reported back, and logs unmatched transactions for reconciliation.
- **Refund**: `payment_helcim.api.refund` (Accounts Manager), for transactions in a closed batch; same-day ones are reversed in Helcim. The return Payment Entry stays a manual accounting step.

Credentials (API token, webhook verifier token) are written by the deploy pipeline from OpenBao;
never enter them by hand or commit them.

License: AGPL-3.0-or-later. Portions are adapted from frappe/payments (MIT); see NOTICE.
