# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/accounts/doctype/sales_invoice/sales_invoice.py (erpnext v16.62.0, GPL-3.0) by
# its AST, then edited by hand. Hand-typed: the make_sales_return mapper.
from collections.abc import Mapping
from frappe.model.document import Document
from frappe.types import DF
from collections.abc import Generator as _Generator
from contextlib import contextmanager

from erpnext.stock.doctype.delivery_note.delivery_note import DeliveryNote
from frappe.database.database import FieldValue
from frappe import _dict
# The child-table controllers its DF.Table fields name (the source imports them under TYPE_CHECKING).
from erpnext.accounts.doctype.item_wise_tax_detail.item_wise_tax_detail import ItemWiseTaxDetail
from erpnext.accounts.doctype.payment_schedule.payment_schedule import PaymentSchedule
from erpnext.accounts.doctype.pricing_rule_detail.pricing_rule_detail import PricingRuleDetail
from erpnext.accounts.doctype.sales_invoice_advance.sales_invoice_advance import SalesInvoiceAdvance
from erpnext.accounts.doctype.sales_invoice_item.sales_invoice_item import SalesInvoiceItem
from erpnext.accounts.doctype.sales_invoice_payment.sales_invoice_payment import SalesInvoicePayment
from erpnext.accounts.doctype.sales_invoice_timesheet.sales_invoice_timesheet import SalesInvoiceTimesheet
from erpnext.accounts.doctype.sales_taxes_and_charges.sales_taxes_and_charges import SalesTaxesandCharges
from erpnext.accounts.doctype.tax_withholding_entry.tax_withholding_entry import TaxWithholdingEntry
from erpnext.selling.doctype.sales_team.sales_team import SalesTeam
from erpnext.stock.doctype.packed_item.packed_item import PackedItem
from collections import defaultdict
import frappe
import frappe.utils
from frappe import _, msgprint, throw
from frappe.contacts.doctype.address.address import get_address_display
from frappe.model.mapper import get_mapped_doc
from frappe.model.utils import get_fetch_values
from frappe.query_builder import Case
from frappe.utils import add_days, cint, cstr, flt, formatdate, get_datetime, get_link_to_form, getdate, nowdate, strip_html
from frappe.utils.data import comma_and
import erpnext
from erpnext.accounts.deferred_revenue import get_already_booked_amounts, validate_deferred_revenue_return_cancellation, validate_service_stop_date
from erpnext.accounts.doctype.dunning.dunning import get_invoice_outstanding, get_payment_schedule_outstanding
from erpnext.accounts.doctype.loyalty_program.loyalty_program import get_loyalty_program_details_with_points, validate_loyalty_points
from erpnext.accounts.doctype.mode_of_payment.mode_of_payment import validate_enabled_mode_of_payment
from erpnext.accounts.doctype.pricing_rule.utils import update_coupon_code_count, validate_coupon_code
from erpnext.accounts.doctype.repost_accounting_ledger.repost_accounting_ledger import validate_docs_for_deferred_accounting, validate_docs_for_voucher_types
from erpnext.accounts.doctype.tax_withholding_entry.tax_withholding_entry import SalesTaxWithholding
from erpnext.accounts.general_ledger import get_round_off_account_and_cost_center
from erpnext.accounts.party import CROSS_PARTY_FIELD_NO_MAP, get_due_date, get_party_account, get_party_details
from erpnext.accounts.utils import get_account_currency, refresh_subscription_status, update_voucher_outstanding
from erpnext.assets.doctype.asset.asset import split_asset
from erpnext.assets.doctype.asset.depreciation import depreciate_asset, get_asset_disposal_values, get_gl_entries_on_asset_disposal, get_gl_entries_on_asset_regain, get_last_depreciation_date, reset_depreciation_schedule, reverse_depreciation_entry_made_on_disposal
from erpnext.assets.doctype.asset_activity.asset_activity import add_asset_activity
from erpnext.controllers.accounts_controller import validate_account_head
from erpnext.controllers.selling_controller import SellingController
from erpnext.projects.doctype.timesheet.timesheet import get_projectwise_timesheet_data
from erpnext.setup.doctype.company.company import update_company_current_month_sales
from erpnext.setup.doctype.terms_and_conditions.terms_and_conditions import clear_inapplicable_terms
from erpnext.setup.utils import get_exchange_rate
from erpnext.stock.doctype.delivery_note.delivery_note import update_billed_amount_based_on_so
from erpnext.stock.utils import get_bin_qty_map
form_grid_templates: dict[str, str]
NO_EXPIRY_DATE: str
class PartialPaymentValidationError(frappe.ValidationError):
	...
class SalesInvoice(SellingController):
	account_for_change_amount: DF.Link | None
	additional_discount_account: DF.Link | None
	additional_discount_percentage: DF.Float
	address_display: DF.TextEditor | None
	advances: DF.Table[SalesInvoiceAdvance]
	against_income_account: DF.SmallText | None
	allocate_advances_automatically: DF.Check
	amended_from: DF.Link | None
	amount_eligible_for_commission: DF.Currency
	apply_discount_on: DF.Literal['', 'Grand Total', 'Net Total']
	apply_tds: DF.Check
	auto_repeat: DF.Link | None
	base_change_amount: DF.Currency
	base_discount_amount: DF.Currency
	base_grand_total: DF.Currency
	base_in_words: DF.SmallText | None
	base_net_total: DF.Currency
	base_paid_amount: DF.Currency
	base_rounded_total: DF.Currency
	base_rounding_adjustment: DF.Currency
	base_total: DF.Currency
	base_total_taxes_and_charges: DF.Currency
	base_write_off_amount: DF.Currency
	cash_bank_account: DF.Link | None
	change_amount: DF.Currency
	commission_rate: DF.Float
	company: DF.Link
	company_address: DF.Link | None
	company_address_display: DF.TextEditor | None
	company_contact_person: DF.Link | None
	company_tax_id: DF.Data | None
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.SmallText | None
	contact_person: DF.Link | None
	conversion_rate: DF.Float
	cost_center: DF.Link | None
	coupon_code: DF.Link | None
	currency: DF.Link
	customer: DF.Link
	customer_address: DF.Link | None
	customer_group: DF.Link | None
	customer_name: DF.SmallText | None
	debit_to: DF.Link
	disable_rounded_total: DF.Check
	discount_amount: DF.Currency
	dispatch_address: DF.TextEditor | None
	dispatch_address_name: DF.Link | None
	dont_create_loyalty_points: DF.Check
	due_date: DF.Date | None
	from_date: DF.Date | None
	grand_total: DF.Currency
	group_same_items: DF.Check
	has_subcontracted: DF.Check
	ignore_default_payment_terms_template: DF.Check
	ignore_pricing_rule: DF.Check
	ignore_tax_withholding_threshold: DF.Check
	in_words: DF.SmallText | None
	incoterm: DF.Link | None
	inter_company_invoice_reference: DF.Link | None
	is_cash_or_non_trade_discount: DF.Check
	is_consolidated: DF.Check
	is_created_using_pos: DF.Check
	is_debit_note: DF.Check
	is_discounted: DF.Check
	is_internal_customer: DF.Check
	is_opening: DF.Literal['No', 'Yes']
	is_pos: DF.Check
	is_return: DF.Check
	item_wise_tax_details: DF.Table[ItemWiseTaxDetail]
	items: DF.Table[SalesInvoiceItem]
	language: DF.Link | None
	letter_head: DF.Link | None
	loyalty_amount: DF.Currency
	loyalty_points: DF.Int
	loyalty_program: DF.Link | None
	loyalty_redemption_account: DF.Link | None
	loyalty_redemption_cost_center: DF.Link | None
	named_place: DF.Data | None
	naming_series: DF.Data
	net_total: DF.Currency
	only_include_allocated_payments: DF.Check
	other_charges_calculation: DF.TextEditor | None
	outstanding_amount: DF.Currency
	override_tax_withholding_entries: DF.Check
	packed_items: DF.Table[PackedItem]
	paid_amount: DF.Currency
	party_account_currency: DF.Link | None
	payment_schedule: DF.Table[PaymentSchedule]
	payment_terms_template: DF.Link | None
	payments: DF.Table[SalesInvoicePayment]
	plc_conversion_rate: DF.Float
	po_date: DF.Date | None
	po_no: DF.Data | None
	pos_closing_entry: DF.Link | None
	pos_profile: DF.Link | None
	posting_date: DF.Date
	posting_time: DF.Time | None
	price_list_currency: DF.Link
	pricing_rules: DF.Table[PricingRuleDetail]
	project: DF.Link | None
	redeem_loyalty_points: DF.Check
	remarks: DF.SmallText | None
	represents_company: DF.Link | None
	return_against: DF.Link | None
	rounded_total: DF.Currency
	rounding_adjustment: DF.Currency
	sales_partner: DF.Link | None
	sales_team: DF.Table[SalesTeam]
	scan_barcode: DF.Data | None
	select_print_heading: DF.Link | None
	selling_price_list: DF.Link
	set_posting_time: DF.Check
	set_target_warehouse: DF.Link | None
	set_warehouse: DF.Link | None
	shipping_address: DF.TextEditor | None
	shipping_address_name: DF.Link | None
	shipping_rule: DF.Link | None
	status: DF.Literal['', 'Draft', 'Return', 'Credit Note Issued', 'Submitted', 'Paid', 'Partly Paid', 'Unpaid', 'Unpaid and Discounted', 'Partly Paid and Discounted', 'Overdue and Discounted', 'Overdue', 'Cancelled', 'Internal Transfer']
	subscription: DF.Link | None
	tax_category: DF.Link | None
	tax_id: DF.Data | None
	tax_withholding_entries: DF.Table[TaxWithholdingEntry]
	tax_withholding_group: DF.Link | None
	taxes: DF.Table[SalesTaxesandCharges]
	taxes_and_charges: DF.Link | None
	tc_name: DF.Link | None
	terms: DF.TextEditor | None
	territory: DF.Link | None
	timesheets: DF.Table[SalesInvoiceTimesheet]
	title: DF.Data | None
	to_date: DF.Date | None
	total: DF.Currency
	total_advance: DF.Currency
	total_billing_amount: DF.Currency
	total_billing_hours: DF.Float
	total_commission: DF.Currency
	total_net_weight: DF.Float
	total_qty: DF.Float
	total_taxes_and_charges: DF.Currency
	unrealized_profit_loss_account: DF.Link | None
	update_billed_amount_in_delivery_note: DF.Check
	update_billed_amount_in_sales_order: DF.Check
	update_outstanding_for_self: DF.Check
	update_stock: DF.Check
	use_company_roundoff_cost_center: DF.Check
	utm_campaign: DF.Link | None
	utm_content: DF.Data | None
	utm_medium: DF.Link | None
	utm_source: DF.Link | None
	write_off_account: DF.Link | None
	write_off_amount: DF.Currency
	write_off_cost_center: DF.Link | None
	write_off_outstanding_amount_automatically: DF.Check
	def __init__(self, *args: object, **kwargs: object) -> None: ...
	def set_indicator(self) -> None: ...
	def onload(self) -> None: ...
	def validate(self) -> None: ...
	def before_save(self) -> None: ...
	def before_submit(self) -> None: ...
	def on_submit(self) -> None: ...
	def before_cancel(self) -> None: ...
	def on_cancel(self) -> None: ...
	# sales_invoice.py:894. The POS fields (print_format, allow_edit_rate, ...) when the invoice is a POS invoice, else None.
	def set_missing_values(self, for_validate: bool = ...) -> dict[str, object] | None: ...
	def on_update_after_submit(self) -> None: ...
	def get_warehouse(self) -> str | None: ...
	def set_asset_disposal_values(self) -> None: ...
	def get_gle_for_change_amount(self) -> list[dict]: ...
	def delete_loyalty_point_entry(self) -> None: ...
	def set_status(self, update: bool = ..., status: str | None = ..., update_modified: bool = ...) -> None: ...
	status_updater: list[dict[str, object]]
	ignore_linked_doctypes: tuple[str, ...]
	invoice_type_in_pos: str | None
	indicator_title: str
	indicator_color: str
def is_overdue(doc: Document, total: float) -> bool | None: ...
def get_inter_company_counterpart(doctype: str) -> tuple[str, str]: ...
def get_list_context(context: Mapping[str, object] | None = ...) -> _dict[str, object]: ...
def get_bank_cash_account(mode_of_payment: str, company: str) -> dict[str, FieldValue]: ...
def make_delivery_note(source_name: str, target_doc: Document | str | None = ...) -> DeliveryNote: ...
# sales_invoice.py:2965: an unsaved return (credit note) against the invoice.
def make_sales_return(source_name: str, target_doc: str | Mapping[str, object] | Document | None = ...) -> SalesInvoice: ...
