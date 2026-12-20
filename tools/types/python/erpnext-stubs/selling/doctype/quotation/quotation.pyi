# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/selling/doctype/quotation/quotation.py (erpnext v16.62.0, GPL-3.0) by its AST,
# then edited by hand. Hand-typed: the make_sales_order and make_sales_invoice mappers (untyped in quotation.py; their
# dicts are JSON objects, so dict[str, Any], as sales_order.py's make_sales_invoice takes them).
from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder
from frappe.model.document import Document
from frappe.types import DF
from typing import Any
from collections.abc import Generator as _Generator
from contextlib import contextmanager

from collections.abc import Mapping
from frappe import _dict
# The child-table controllers its DF.Table fields name (the source imports them under TYPE_CHECKING).
from erpnext.accounts.doctype.item_wise_tax_detail.item_wise_tax_detail import ItemWiseTaxDetail
from erpnext.accounts.doctype.payment_schedule.payment_schedule import PaymentSchedule
from erpnext.accounts.doctype.pricing_rule_detail.pricing_rule_detail import PricingRuleDetail
from erpnext.accounts.doctype.sales_taxes_and_charges.sales_taxes_and_charges import SalesTaxesandCharges
from erpnext.crm.doctype.competitor_detail.competitor_detail import CompetitorDetail
from erpnext.selling.doctype.quotation_item.quotation_item import QuotationItem
from erpnext.setup.doctype.quotation_lost_reason_detail.quotation_lost_reason_detail import QuotationLostReasonDetail
from erpnext.stock.doctype.packed_item.packed_item import PackedItem
import json
import frappe
from frappe import _
from frappe.model.mapper import get_mapped_doc
from frappe.utils import add_days, cint, flt, getdate, nowdate
from erpnext.accounts.doctype.pricing_rule.utils import validate_coupon_code
from erpnext.controllers.mapper import get_qty_already_mapped
from erpnext.controllers.selling_controller import SellingController
from erpnext.manufacturing.doctype.blanket_order.blanket_order import validate_against_blanket_order
form_grid_templates: dict[str, str]
class Quotation(SellingController):
	additional_discount_percentage: DF.Float
	address_display: DF.TextEditor | None
	amended_from: DF.Link | None
	apply_discount_on: DF.Literal['', 'Grand Total', 'Net Total']
	auto_repeat: DF.Link | None
	base_discount_amount: DF.Currency
	base_grand_total: DF.Currency
	base_in_words: DF.Data | None
	base_net_total: DF.Currency
	base_rounded_total: DF.Currency
	base_rounding_adjustment: DF.Currency
	base_total: DF.Currency
	base_total_taxes_and_charges: DF.Currency
	company: DF.Link
	company_address: DF.Link | None
	company_address_display: DF.TextEditor | None
	company_contact_person: DF.Link | None
	competitors: DF.TableMultiSelect[CompetitorDetail]
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.SmallText | None
	contact_person: DF.Link | None
	conversion_rate: DF.Float
	coupon_code: DF.Link | None
	currency: DF.Link
	customer_address: DF.Link | None
	customer_group: DF.Link | None
	customer_name: DF.Data | None
	disable_rounded_total: DF.Check
	discount_amount: DF.Currency
	enq_det: DF.Text | None
	grand_total: DF.Currency
	group_same_items: DF.Check
	has_unit_price_items: DF.Check
	ignore_pricing_rule: DF.Check
	in_words: DF.Data | None
	incoterm: DF.Link | None
	item_wise_tax_details: DF.Table[ItemWiseTaxDetail]
	items: DF.Table[QuotationItem]
	language: DF.Link | None
	letter_head: DF.Link | None
	lost_reasons: DF.TableMultiSelect[QuotationLostReasonDetail]
	named_place: DF.Data | None
	naming_series: DF.Data
	net_total: DF.Currency
	opportunity: DF.Link | None
	order_lost_reason: DF.SmallText | None
	order_type: DF.Literal['', 'Sales', 'Maintenance', 'Shopping Cart']
	other_charges_calculation: DF.TextEditor | None
	packed_items: DF.Table[PackedItem]
	party_name: DF.DynamicLink | None
	payment_schedule: DF.Table[PaymentSchedule]
	payment_terms_template: DF.Link | None
	plc_conversion_rate: DF.Float
	price_list_currency: DF.Link
	pricing_rules: DF.Table[PricingRuleDetail]
	quotation_to: DF.Link
	referral_sales_partner: DF.Link | None
	rounded_total: DF.Currency
	rounding_adjustment: DF.Currency
	scan_barcode: DF.Data | None
	select_print_heading: DF.Link | None
	selling_price_list: DF.Link
	shipping_address: DF.TextEditor | None
	shipping_address_name: DF.Link | None
	shipping_rule: DF.Link | None
	status: DF.Literal['Draft', 'Open', 'Replied', 'Partially Ordered', 'Ordered', 'Lost', 'Cancelled', 'Expired']
	supplier_quotation: DF.Link | None
	tax_category: DF.Link | None
	taxes: DF.Table[SalesTaxesandCharges]
	taxes_and_charges: DF.Link | None
	tc_name: DF.Link | None
	terms: DF.TextEditor | None
	territory: DF.Link | None
	title: DF.Data | None
	total: DF.Currency
	total_net_weight: DF.Float
	total_qty: DF.Float
	total_taxes_and_charges: DF.Currency
	transaction_date: DF.Date
	utm_campaign: DF.Link | None
	utm_content: DF.Data | None
	utm_medium: DF.Link | None
	utm_source: DF.Link | None
	valid_till: DF.Date | None
	def set_indicator(self) -> None: ...
	def before_validate(self) -> None: ...
	def validate(self) -> None: ...
	def after_insert(self) -> None: ...
	def before_submit(self) -> None: ...
	def update_lead(self) -> None: ...
	def on_submit(self) -> None: ...
	def before_cancel(self) -> None: ...
	def on_cancel(self) -> None: ...
	indicator_color: str
	indicator_title: str
	with_items: int
def get_list_context(context: Mapping[str, object] | None = ...) -> _dict[str, object]: ...
# quotation.py:434 and 604: unsaved documents mapped from the quotation.
def make_sales_order(
	source_name: str,
	target_doc: str | dict[str, Any] | Document | None = ...,
	args: str | dict[str, Any] | None = ...,
) -> SalesOrder: ...
def _make_sales_order(source_name: str, target_doc: Document | str | None = ..., ignore_permissions: bool = ..., args: dict[str, object] | str | None = ...) -> SalesOrder: ...
def get_opportunities_of_quotations(quotations: list[str]) -> set[str]: ...
def make_sales_invoice(
	source_name: str,
	target_doc: str | dict[str, Any] | Document | None = ...,
	args: str | dict[str, Any] | None = ...,
) -> SalesInvoice: ...
