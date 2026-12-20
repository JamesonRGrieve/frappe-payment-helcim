# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/journal_entry/journal_entry.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.journal_entry_account.journal_entry_account import JournalEntryAccount
from erpnext.accounts.doctype.tax_withholding_entry.tax_withholding_entry import TaxWithholdingEntry
from erpnext.controllers.accounts_controller import AccountsController
from frappe.types import DF
class JournalEntry(AccountsController):
	accounts: DF.Table[JournalEntryAccount]
	amended_from: DF.Link | None
	apply_tds: DF.Check
	auto_repeat: DF.Link | None
	bill_date: DF.Date | None
	bill_no: DF.Data | None
	cheque_date: DF.Date | None
	cheque_no: DF.Data | None
	clearance_date: DF.Date | None
	company: DF.Link
	custom_remark: DF.Check
	difference: DF.Currency
	due_date: DF.Date | None
	finance_book: DF.Link | None
	for_all_stock_asset_accounts: DF.Check
	from_template: DF.Link | None
	ignore_tax_withholding_threshold: DF.Check
	inter_company_journal_entry_reference: DF.Link | None
	is_opening: DF.Literal['No', 'Yes']
	is_system_generated: DF.Check
	letter_head: DF.Link | None
	mode_of_payment: DF.Link | None
	multi_currency: DF.Check
	naming_series: DF.Data
	override_tax_withholding_entries: DF.Check
	party_not_required: DF.Check
	pay_to_recd_from: DF.Data | None
	payment_order: DF.Link | None
	periodic_entry_difference_account: DF.Link | None
	posting_date: DF.Date
	process_deferred_accounting: DF.Link | None
	remark: DF.SmallText | None
	reversal_of: DF.Link | None
	select_print_heading: DF.Link | None
	stock_asset_account: DF.Link | None
	stock_entry: DF.Link | None
	tax_withholding_category: DF.Link | None
	tax_withholding_entries: DF.Table[TaxWithholdingEntry]
	tax_withholding_group: DF.Link | None
	title: DF.Data | None
	total_amount: DF.Currency
	total_amount_currency: DF.Link | None
	total_amount_in_words: DF.Data | None
	total_credit: DF.Currency
	total_debit: DF.Currency
	user_remark: DF.SmallText | None
	voucher_type: DF.Literal['Journal Entry', 'Inter Company Journal Entry', 'Bank Entry', 'Cash Entry', 'Credit Card Entry', 'Debit Note', 'Credit Note', 'Contra Entry', 'Excise Entry', 'Write Off Entry', 'Opening Entry', 'Depreciation Entry', 'Asset Disposal', 'Periodic Accounting Entry', 'Exchange Rate Revaluation', 'Exchange Gain Or Loss', 'Deferred Revenue', 'Deferred Expense']
	write_off_amount: DF.Currency
	write_off_based_on: DF.Literal['Accounts Receivable', 'Accounts Payable']
	def validate(self) -> None: ...
	def before_submit(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_update_after_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
