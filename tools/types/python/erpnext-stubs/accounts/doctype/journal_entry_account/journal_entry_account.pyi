# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/journal_entry_account/journal_entry_account.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class JournalEntryAccount(Document):
	account: DF.Link
	account_type: DF.Data | None
	cost_center: DF.Link | None
	party_type: DF.Link | None
	party: DF.DynamicLink | None
	account_currency: DF.Link | None
	exchange_rate: DF.Float | None
	debit_in_account_currency: DF.Currency | None
	debit: DF.Currency | None
	credit_in_account_currency: DF.Currency | None
	credit: DF.Currency | None
	reference_type: DF.Literal['', 'Sales Invoice', 'Purchase Invoice', 'Journal Entry', 'Sales Order', 'Purchase Order', 'Expense Claim', 'Asset', 'Loan', 'Payroll Entry', 'Employee Advance', 'Exchange Rate Revaluation', 'Invoice Discounting', 'Fees', 'Full and Final Statement', 'Payment Entry', 'Bank Transaction'] | None
	reference_name: DF.DynamicLink | None
	reference_due_date: DF.Date | None
	project: DF.Link | None
	is_advance: DF.Literal['No', 'Yes'] | None
	user_remark: DF.SmallText | None
	against_account: DF.Text | None
	bank_account: DF.Link | None
	reference_detail_no: DF.Data | None
	advance_voucher_type: DF.Link | None
	advance_voucher_no: DF.DynamicLink | None
	is_tax_withholding_account: DF.Check | None
