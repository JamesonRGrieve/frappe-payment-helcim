# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/accounts_settings/accounts_settings.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.repost_allowed_types.repost_allowed_types import RepostAllowedTypes
from frappe.model.document import Document
from frappe.types import DF
class AccountsSettings(Document):
	add_taxes_from_item_tax_template: DF.Check
	add_taxes_from_taxes_and_charges_template: DF.Check
	allow_multi_currency_invoices_against_single_party_account: DF.Check
	allow_pegged_currencies_exchange_rates: DF.Check
	allow_stale: DF.Check
	auto_reconcile_payments: DF.Check
	auto_reconciliation_job_trigger: DF.Int
	automatically_fetch_payment_terms: DF.Check
	automatically_process_deferred_accounting_entry: DF.Check
	automatically_run_rules_on_unreconciled_transactions: DF.Check
	book_asset_depreciation_entry_automatically: DF.Check
	book_deferred_entries_based_on: DF.Literal['Days', 'Months']
	book_deferred_entries_via_journal_entry: DF.Check
	book_stock_expense_gl_entries: DF.Check
	book_tax_discount_loss: DF.Check
	calculate_depr_using_total_days: DF.Check
	check_supplier_invoice_uniqueness: DF.Check
	confirm_before_resetting_posting_date: DF.Check
	create_pr_in_draft_status: DF.Check
	credit_controller: DF.Link | None
	default_ageing_range: DF.Data | None
	delete_linked_ledger_entries: DF.Check
	determine_address_tax_category_from: DF.Literal['Billing Address', 'Shipping Address']
	disable_include_dimensions: DF.Check
	enable_accounting_dimensions: DF.Check
	enable_common_party_accounting: DF.Check
	enable_discounts_and_margin: DF.Check
	enable_fuzzy_matching: DF.Check
	enable_immutable_ledger: DF.Check
	enable_loyalty_point_program: DF.Check
	enable_overdue_billing_threshold: DF.Check
	enable_party_matching: DF.Check
	enable_subscription: DF.Check
	exchange_gain_loss_posting_date: DF.Literal['Invoice', 'Payment', 'Reconciliation Date']
	fetch_payment_schedule_in_payment_request: DF.Check
	fetch_valuation_rate_for_internal_transaction: DF.Check
	general_ledger_remarks_length: DF.Int
	ignore_account_closing_balance: DF.Check
	ignore_is_opening_check_for_reporting: DF.Check
	maintain_same_internal_transaction_rate: DF.Check
	maintain_same_rate_action: DF.Literal['Stop', 'Warn']
	make_payment_via_journal_entry: DF.Check
	merge_similar_account_heads: DF.Check
	over_billing_allowance: DF.Currency
	pcv_job_timeout: DF.Int
	receivable_payable_fetch_method: DF.Literal['Buffered Cursor', 'UnBuffered Cursor']
	receivable_payable_remarks_length: DF.Int
	reconciliation_queue_size: DF.Int
	repost_allowed_types: DF.Table[RepostAllowedTypes]
	role_allowed_to_bypass_overdue_billing: DF.Link | None
	role_allowed_to_over_bill: DF.Link | None
	role_to_notify_on_depreciation_failure: DF.Link | None
	role_to_override_stop_action: DF.Link | None
	round_row_wise_tax: DF.Check
	show_balance_in_coa: DF.Check
	show_inclusive_tax_in_print: DF.Check
	show_payment_schedule_in_print: DF.Check
	show_taxes_as_table_in_print: DF.Check
	stale_days: DF.Int
	submit_journal_entries: DF.Check
	transfer_match_days: DF.Int
	unlink_advance_payment_on_cancelation_of_order: DF.Check
	unlink_payment_on_cancellation_of_invoice: DF.Check
	use_legacy_budget_controller: DF.Check
	use_legacy_controller_for_pcv: DF.Check
	def validate(self) -> None: ...
