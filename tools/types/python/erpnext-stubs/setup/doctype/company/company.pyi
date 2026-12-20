# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/setup/doctype/company/company.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.types import DF
from frappe.utils.nestedset import NestedSet
class Company(NestedSet):
	abbr: DF.Data
	accounts_frozen_till_date: DF.Date | None
	accumulated_depreciation_account: DF.Link | None
	allow_account_creation_against_child_company: DF.Check
	asset_received_but_not_billed: DF.Link | None
	auto_err_frequency: DF.Literal['Daily', 'Weekly', 'Monthly']
	auto_exchange_rate_revaluation: DF.Check
	book_advance_payments_in_separate_party_account: DF.Check
	capital_work_in_progress_account: DF.Link | None
	chart_of_accounts: DF.Literal[None]
	company_description: DF.TextEditor | None
	company_logo: DF.AttachImage | None
	company_name: DF.Data
	cost_center: DF.Link | None
	country: DF.Link
	create_chart_of_accounts_based_on: DF.Literal['', 'Standard Template', 'Existing Company']
	credit_limit: DF.Currency
	date_of_commencement: DF.Date | None
	date_of_establishment: DF.Date | None
	date_of_incorporation: DF.Date | None
	default_advance_paid_account: DF.Link | None
	default_advance_received_account: DF.Link | None
	default_bank_account: DF.Link | None
	default_buying_terms: DF.Link | None
	default_cash_account: DF.Link | None
	default_currency: DF.Link
	default_deferred_expense_account: DF.Link | None
	default_deferred_revenue_account: DF.Link | None
	default_discount_account: DF.Link | None
	default_expense_account: DF.Link | None
	default_fg_warehouse: DF.Link | None
	default_finance_book: DF.Link | None
	default_holiday_list: DF.Link | None
	default_in_transit_warehouse: DF.Link | None
	default_income_account: DF.Link | None
	default_inventory_account: DF.Link | None
	default_letter_head: DF.Link | None
	default_manufacturing_variance_account: DF.Link | None
	default_operating_cost_account: DF.Link | None
	default_payable_account: DF.Link | None
	default_provisional_account: DF.Link | None
	default_purchase_price_variance_account: DF.Link | None
	default_receivable_account: DF.Link | None
	default_sales_contact: DF.Link | None
	default_scrap_warehouse: DF.Link | None
	default_selling_terms: DF.Link | None
	default_warehouse: DF.Link | None
	default_warehouse_for_sales_return: DF.Link | None
	default_wip_warehouse: DF.Link | None
	depreciation_cost_center: DF.Link | None
	depreciation_expense_account: DF.Link | None
	disposal_account: DF.Link | None
	domain: DF.Data | None
	email: DF.Data | None
	enable_item_wise_inventory_account: DF.Check
	enable_perpetual_inventory: DF.Check
	enable_provisional_accounting_for_non_stock_items: DF.Check
	exception_budget_approver_role: DF.Link | None
	exchange_gain_loss_account: DF.Link | None
	existing_company: DF.Link | None
	expenses_added_to_stock_account: DF.Link | None
	expenses_added_to_stock_contra_account: DF.Link | None
	fax: DF.Data | None
	is_group: DF.Check
	lft: DF.Int
	monthly_sales_target: DF.Currency
	old_parent: DF.Data | None
	parent_company: DF.Link | None
	payment_terms: DF.Link | None
	phone_no: DF.Data | None
	purchase_expense_account: DF.Link | None
	purchase_expense_contra_account: DF.Link | None
	reconcile_on_advance_payment_date: DF.Check
	reconciliation_takes_effect_on: DF.Literal['Advance Payment Date', 'Oldest Of Invoice Or Advance', 'Reconciliation Date']
	registration_details: DF.Code | None
	reporting_currency: DF.Link | None
	rgt: DF.Int
	role_allowed_for_frozen_entries: DF.Link | None
	round_off_account: DF.Link | None
	round_off_cost_center: DF.Link | None
	round_off_for_opening: DF.Link | None
	sales_monthly_history: DF.SmallText | None
	sample_retention_warehouse: DF.Link | None
	series_for_depreciation_entry: DF.Data | None
	service_expense_account: DF.Link | None
	stock_adjustment_account: DF.Link | None
	stock_received_but_not_billed: DF.Link | None
	submit_err_jv: DF.Check
	tax_id: DF.Data | None
	total_monthly_sales: DF.Currency
	transactions_annual_history: DF.Code | None
	unrealized_exchange_gain_loss_account: DF.Link | None
	unrealized_profit_loss_account: DF.Link | None
	valuation_method: DF.Literal['FIFO', 'Moving Average', 'LIFO']
	website: DF.Data | None
	write_off_account: DF.Link | None
	def validate(self) -> None: ...
	def validate_currency(self) -> None: ...
