# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/account/account.py (erpnext v16, field types only from its doctype JSON).
from frappe.utils.nestedset import NestedSet
from frappe.types import DF
class Account(NestedSet):
	account_name: DF.Data
	account_number: DF.Data | None
	is_group: DF.Check | None
	company: DF.Link
	root_type: DF.Literal['', 'Asset', 'Liability', 'Income', 'Expense', 'Equity'] | None
	report_type: DF.Literal['', 'Balance Sheet', 'Profit and Loss'] | None
	account_currency: DF.Link | None
	parent_account: DF.Link
	account_type: DF.Literal['', 'Accumulated Depreciation', 'Asset Received But Not Billed', 'Bank', 'Cash', 'Chargeable', 'Capital Work in Progress', 'Cost of Goods Sold', 'Current Asset', 'Current Liability', 'Depreciation', 'Direct Expense', 'Direct Income', 'Equity', 'Expense Account', 'Expenses Included In Asset Valuation', 'Expenses Included In Valuation', 'Fixed Asset', 'Income Account', 'Indirect Expense', 'Indirect Income', 'Liability', 'Payable', 'Receivable', 'Round Off', 'Round Off for Opening', 'Stock', 'Stock Adjustment', 'Stock Received But Not Billed', 'Service Received But Not Billed', 'Tax', 'Temporary'] | None
	tax_rate: DF.Float | None
	freeze_account: DF.Literal['No', 'Yes'] | None
	balance_must_be: DF.Literal['', 'Debit', 'Credit'] | None
	lft: DF.Int | None
	rgt: DF.Int | None
	old_parent: DF.Data | None
	include_in_gross: DF.Check | None
	disabled: DF.Check | None
	account_category: DF.Link | None
