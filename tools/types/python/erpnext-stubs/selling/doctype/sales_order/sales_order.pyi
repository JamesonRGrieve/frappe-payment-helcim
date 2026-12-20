# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/selling/doctype/sales_order/sales_order.py (erpnext v16.62.0, GPL-3.0) by its
# AST, then edited by hand. Hand-typed: the make_sales_invoice mapper.
from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
from collections.abc import Generator as _Generator
from contextlib import contextmanager

from erpnext.buying.doctype.purchase_order.purchase_order import PurchaseOrder
from erpnext.maintenance.doctype.maintenance_visit.maintenance_visit import MaintenanceVisit
from erpnext.projects.doctype.project.project import Project
from erpnext.stock.doctype.delivery_note.delivery_note import DeliveryNote
from frappe.database.database import Row
from collections.abc import Mapping, Sequence
from frappe import _dict
# The child-table controllers its DF.Table fields name (the source imports them under TYPE_CHECKING).
from erpnext.accounts.doctype.item_wise_tax_detail.item_wise_tax_detail import ItemWiseTaxDetail
from erpnext.accounts.doctype.payment_schedule.payment_schedule import PaymentSchedule
from erpnext.accounts.doctype.pricing_rule_detail.pricing_rule_detail import PricingRuleDetail
from erpnext.accounts.doctype.sales_taxes_and_charges.sales_taxes_and_charges import SalesTaxesandCharges
from erpnext.selling.doctype.sales_order_item.sales_order_item import SalesOrderItem
from erpnext.selling.doctype.sales_team.sales_team import SalesTeam
from erpnext.stock.doctype.packed_item.packed_item import PackedItem
import json
from collections import defaultdict
from typing import Any, Literal
import frappe
import frappe.utils
from frappe import _, qb
from frappe.contacts.doctype.address.address import get_company_address
from frappe.desk.notifications import clear_doctype_notifications
from frappe.model.document import Document
from frappe.types import DF
from frappe.model.mapper import get_mapped_doc
from frappe.model.utils import get_fetch_values
from frappe.query_builder import Case
from frappe.query_builder.functions import Abs, IfNull, Round, Sum
from frappe.utils import add_days, cint, cstr, flt, get_link_to_form, getdate, nowdate, parse_json, strip_html
from pypika import Order
from erpnext.accounts.doctype.pricing_rule.utils import validate_coupon_code
from erpnext.accounts.doctype.sales_invoice.sales_invoice import unlink_inter_company_doc, update_linked_doc, validate_inter_company_party
from erpnext.accounts.party import CROSS_PARTY_FIELD_NO_MAP, get_party_account
from erpnext.buying.utils import check_on_hold_or_closed_status, get_qty_to_order
from erpnext.controllers.mapper import get_qty_already_mapped
from erpnext.controllers.selling_controller import SellingController
from erpnext.manufacturing.doctype.blanket_order.blanket_order import validate_against_blanket_order
from erpnext.manufacturing.doctype.production_plan.production_plan import get_items_for_material_requests, get_sales_orders
from erpnext.selling.doctype.customer.customer import check_credit_limit, is_sales_order_credit_check_bypassed
from erpnext.setup.doctype.item_group.item_group import get_item_group_defaults
from erpnext.stock.doctype.item.item import get_item_defaults
from erpnext.stock.doctype.packed_item.packed_item import get_order_packed_item_pairs, make_packing_list
from erpnext.stock.doctype.stock_reservation_entry.stock_reservation_entry import clear_reserve_stock_if_disabled, get_sre_details_for_voucher, get_sre_reserved_qty_details_for_voucher, get_ssb_bundle_for_voucher, has_reserved_stock
from erpnext.stock.get_item_details import ItemDetailsCtx, _get_bin_details, get_default_bom, get_price_list_rate
from erpnext.stock.stock_balance import get_reserved_qty, update_bin_qty
form_grid_templates: dict[str, str]
LINK_SEARCH_FIELDTYPES: set[str]
class WarehouseRequired(frappe.ValidationError):
	...
class SalesOrder(SellingController):
	additional_discount_percentage: DF.Float
	address_display: DF.TextEditor | None
	advance_paid: DF.Currency
	advance_payment_status: DF.Literal['Not Requested', 'Requested', 'Partially Paid', 'Fully Paid']
	amended_from: DF.Link | None
	amount_eligible_for_commission: DF.Currency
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
	billing_status: DF.Literal['Not Billed', 'Fully Billed', 'Partly Billed', 'Closed']
	commission_rate: DF.Float
	company: DF.Link
	company_address: DF.Link | None
	company_address_display: DF.TextEditor | None
	company_contact_person: DF.Link | None
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.SmallText | None
	contact_person: DF.Link | None
	contact_phone: DF.Data | None
	conversion_rate: DF.Float
	cost_center: DF.Link | None
	coupon_code: DF.Link | None
	currency: DF.Link
	customer: DF.Link
	customer_address: DF.Link | None
	customer_group: DF.Link | None
	customer_name: DF.Data | None
	delivery_date: DF.Date | None
	delivery_status: DF.Literal['Not Delivered', 'Fully Delivered', 'Partly Delivered', 'Closed', 'Not Applicable']
	disable_rounded_total: DF.Check
	discount_amount: DF.Currency
	dispatch_address: DF.TextEditor | None
	dispatch_address_name: DF.Link | None
	from_date: DF.Date | None
	grand_total: DF.Currency
	group_same_items: DF.Check
	has_unit_price_items: DF.Check
	ignore_default_payment_terms_template: DF.Check
	ignore_pricing_rule: DF.Check
	in_words: DF.Data | None
	incoterm: DF.Link | None
	inter_company_order_reference: DF.Link | None
	is_internal_customer: DF.Check
	is_subcontracted: DF.Check
	item_wise_tax_details: DF.Table[ItemWiseTaxDetail]
	items: DF.Table[SalesOrderItem]
	language: DF.Link | None
	letter_head: DF.Link | None
	loyalty_amount: DF.Currency
	loyalty_points: DF.Int
	named_place: DF.Data | None
	naming_series: DF.Data
	net_total: DF.Currency
	order_type: DF.Literal['', 'Sales', 'Maintenance', 'Shopping Cart']
	other_charges_calculation: DF.TextEditor | None
	packed_items: DF.Table[PackedItem]
	party_account_currency: DF.Link | None
	payment_schedule: DF.Table[PaymentSchedule]
	payment_terms_template: DF.Link | None
	per_billed: DF.Percent
	per_delivered: DF.Percent
	per_picked: DF.Percent
	plc_conversion_rate: DF.Float
	po_date: DF.Date | None
	po_no: DF.Data | None
	price_list_currency: DF.Link
	pricing_rules: DF.Table[PricingRuleDetail]
	project: DF.Link | None
	represents_company: DF.Link | None
	reserve_stock: DF.Check
	rounded_total: DF.Currency
	rounding_adjustment: DF.Currency
	sales_partner: DF.Link | None
	sales_team: DF.Table[SalesTeam]
	scan_barcode: DF.Data | None
	select_print_heading: DF.Link | None
	selling_price_list: DF.Link
	set_warehouse: DF.Link | None
	shipping_address: DF.TextEditor | None
	shipping_address_name: DF.Link | None
	shipping_rule: DF.Link | None
	skip_delivery_note: DF.Check
	status: DF.Literal['', 'Draft', 'On Hold', 'To Pay', 'To Deliver and Bill', 'To Bill', 'To Deliver', 'Completed', 'Cancelled', 'Closed']
	tax_category: DF.Link | None
	tax_id: DF.Data | None
	taxes: DF.Table[SalesTaxesandCharges]
	taxes_and_charges: DF.Link | None
	tc_name: DF.Link | None
	terms: DF.TextEditor | None
	territory: DF.Link | None
	title: DF.Data | None
	to_date: DF.Date | None
	total: DF.Currency
	total_commission: DF.Currency
	total_net_weight: DF.Float
	total_qty: DF.Float
	total_taxes_and_charges: DF.Currency
	transaction_date: DF.Date
	transaction_time: DF.Time | None
	utm_campaign: DF.Link | None
	utm_content: DF.Data | None
	utm_medium: DF.Link | None
	utm_source: DF.Link | None
	def __init__(self, *args: object, **kwargs: object) -> None: ...
	def onload(self) -> None: ...
	def set_proforma_onload(self) -> None: ...
	def can_update_items(self) -> bool: ...
	def before_validate(self) -> None: ...
	def validate(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
	def on_trash(self) -> None: ...
	def get_projects(self) -> set[str]: ...
	def update_status(self, status: str) -> None: ...
	def on_update_after_submit(self) -> None: ...
	def before_update_after_submit(self) -> None: ...
	def set_indicator(self) -> None: ...
	def has_unreserved_stock(self, table_name: str = ...) -> bool: ...
	def set_missing_values(self, for_validate: bool = ...) -> None: ...
	status_updater: list[dict[str, object]]
	ignore_linked_doctypes: tuple[str, ...]
	indicator_color: str
	indicator_title: str
def get_unreserved_qty(item: object, reserved_qty_details: dict) -> float: ...
def get_list_context(context: Mapping[str, object] | None = ...) -> _dict[str, object]: ...
def make_project(source_name: str, target_doc: Document | str | None = ...) -> Project: ...
def make_delivery_note(source_name: str, target_doc: Document | str | None = ..., kwargs: dict[str, object] | None = ...) -> DeliveryNote: ...
# sales_order.py:1623: an unsaved Sales Invoice mapped from the order. The source's bare `dict`s are a target doc's
# fields and the JSON args, both keyed by field name: dict[str, Any].
def make_sales_invoice(
	source_name: str,
	target_doc: str | dict[str, Any] | Document | None = ...,
	args: str | dict[str, Any] | None = ...,
	ignore_permissions: bool = ...,
) -> SalesInvoice: ...
def make_maintenance_visit(source_name: str, target_doc: Document | str | None = ...) -> MaintenanceVisit: ...
def get_events(start: str, end: str, filters: str | Mapping[str, object] | None = ...) -> list[Row]: ...
def make_purchase_order(source_name: str, selected_items: str | Sequence[Mapping[str, object]] | None = ..., target_doc: Document | str | None = ...) -> list[PurchaseOrder] | None: ...
def update_status(status: str, name: str) -> None: ...
def get_qty_delivered_by_pick_lists(sales_order: str) -> dict: ...
def has_potentially_billable_items(sales_order: str) -> bool: ...
