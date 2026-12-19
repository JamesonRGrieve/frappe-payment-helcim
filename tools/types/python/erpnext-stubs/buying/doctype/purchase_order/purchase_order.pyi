# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/buying/doctype/purchase_order/purchase_order.py
# (erpnext v16.62.0, GPL-3.0) by its AST: its auto-generated field types, and every method and function as the
# source annotates it (Incomplete where it does not). Other module-level names come through __getattr__.
from typing import Any, Literal

from _typeshed import Incomplete

from erpnext.accounts.doctype.item_wise_tax_detail.item_wise_tax_detail import ItemWiseTaxDetail
from erpnext.accounts.doctype.payment_schedule.payment_schedule import PaymentSchedule
from erpnext.accounts.doctype.pricing_rule_detail.pricing_rule_detail import PricingRuleDetail
from erpnext.accounts.doctype.purchase_taxes_and_charges.purchase_taxes_and_charges import PurchaseTaxesandCharges
from erpnext.buying.doctype.purchase_order_item.purchase_order_item import PurchaseOrderItem
from erpnext.buying.doctype.purchase_order_item_supplied.purchase_order_item_supplied import PurchaseOrderItemSupplied
from erpnext.controllers.buying_controller import BuyingController
from frappe.types import DF

class PurchaseOrder(BuyingController):
	additional_discount_percentage: DF.Float
	address_display: DF.TextEditor | None
	advance_paid: DF.Currency
	advance_payment_status: DF.Literal['Not Initiated', 'Initiated', 'Partially Paid', 'Fully Paid']
	amended_from: DF.Link | None
	apply_discount_on: DF.Literal['', 'Grand Total', 'Net Total']
	auto_repeat: DF.Link | None
	base_discount_amount: DF.Currency
	base_grand_total: DF.Currency
	base_in_words: DF.Data | None
	base_net_total: DF.Currency
	base_rounded_total: DF.Currency
	base_rounding_adjustment: DF.Currency
	base_taxes_and_charges_added: DF.Currency
	base_taxes_and_charges_deducted: DF.Currency
	base_total: DF.Currency
	base_total_taxes_and_charges: DF.Currency
	billing_address: DF.Link | None
	billing_address_display: DF.TextEditor | None
	buying_price_list: DF.Link | None
	company: DF.Link
	contact_display: DF.SmallText | None
	contact_email: DF.SmallText | None
	contact_mobile: DF.SmallText | None
	contact_person: DF.Link | None
	conversion_rate: DF.Float
	cost_center: DF.Link | None
	currency: DF.Link
	customer: DF.Link | None
	customer_contact_display: DF.SmallText | None
	customer_contact_email: DF.Code | None
	customer_contact_mobile: DF.SmallText | None
	customer_contact_person: DF.Link | None
	customer_name: DF.Data | None
	disable_rounded_total: DF.Check
	discount_amount: DF.Currency
	dispatch_address: DF.Link | None
	dispatch_address_display: DF.TextEditor | None
	from_date: DF.Date | None
	grand_total: DF.Currency
	group_same_items: DF.Check
	has_unit_price_items: DF.Check
	ignore_pricing_rule: DF.Check
	in_words: DF.Data | None
	incoterm: DF.Link | None
	inter_company_order_reference: DF.Link | None
	is_internal_supplier: DF.Check
	is_old_subcontracting_flow: DF.Check
	is_subcontracted: DF.Check
	item_wise_tax_details: DF.Table[ItemWiseTaxDetail]
	items: DF.Table[PurchaseOrderItem]
	language: DF.Data | None
	letter_head: DF.Link | None
	mps: DF.Link | None
	named_place: DF.Data | None
	naming_series: DF.Literal['PUR-ORD-.YYYY.-']
	net_total: DF.Currency
	order_confirmation_date: DF.Date | None
	order_confirmation_no: DF.Data | None
	other_charges_calculation: DF.TextEditor | None
	party_account_currency: DF.Link | None
	payment_schedule: DF.Table[PaymentSchedule]
	payment_terms_template: DF.Link | None
	per_billed: DF.Percent
	per_received: DF.Percent
	plc_conversion_rate: DF.Float
	price_list_currency: DF.Link | None
	pricing_rules: DF.Table[PricingRuleDetail]
	project: DF.Link | None
	ref_sq: DF.Link | None
	remarks: DF.SmallText | None
	represents_company: DF.Link | None
	rounded_total: DF.Currency
	rounding_adjustment: DF.Currency
	scan_barcode: DF.Data | None
	schedule_date: DF.Date | None
	select_print_heading: DF.Link | None
	set_from_warehouse: DF.Link | None
	set_reserve_warehouse: DF.Link | None
	set_warehouse: DF.Link | None
	shipping_address: DF.Link | None
	shipping_address_display: DF.TextEditor | None
	shipping_rule: DF.Link | None
	status: DF.Literal['', 'Draft', 'On Hold', 'To Receive and Bill', 'To Bill', 'To Receive', 'Completed', 'Cancelled', 'Closed', 'Delivered']
	supplied_items: DF.Table[PurchaseOrderItemSupplied]
	supplier: DF.Link
	supplier_address: DF.Link | None
	supplier_group: DF.Link | None
	supplier_name: DF.Data | None
	supplier_warehouse: DF.Link | None
	tax_category: DF.Link | None
	taxes: DF.Table[PurchaseTaxesandCharges]
	taxes_and_charges: DF.Link | None
	taxes_and_charges_added: DF.Currency
	taxes_and_charges_deducted: DF.Currency
	tc_name: DF.Link | None
	terms: DF.TextEditor | None
	title: DF.Data | None
	to_date: DF.Date | None
	total: DF.Currency
	total_net_weight: DF.Float
	total_qty: DF.Float
	total_taxes_and_charges: DF.Currency
	transaction_date: DF.Date
	transaction_time: DF.Time | None
	def __init__(self, *args: Incomplete, **kwargs: Incomplete) -> None: ...
	def onload(self) -> Incomplete: ...
	def before_validate(self) -> Incomplete: ...
	def validate(self) -> Incomplete: ...
	def set_last_purchase_rate(self) -> Incomplete: ...
	def set_has_unit_price_items(self) -> Incomplete: ...
	def validate_with_previous_doc(self) -> Incomplete: ...
	def validate_maintain_same_rate(self) -> Incomplete: ...
	def validate_supplier(self) -> Incomplete: ...
	def validate_minimum_order_qty(self) -> Incomplete: ...
	def warn_marginal_min_order_qty(self, itemwise_qty: Incomplete, itemwise_min_order_qty: Incomplete) -> Incomplete: ...
	def validate_bom_for_subcontracting_items(self) -> Incomplete: ...
	def validate_fg_item_for_subcontracting(self) -> Incomplete: ...
	def validate_finished_good_qty(self) -> Incomplete: ...
	def get_schedule_dates(self) -> Incomplete: ...
	def get_last_purchase_rate(self) -> Incomplete: ...
	def update_ordered_qty(self, po_item_rows: Incomplete = ...) -> Incomplete: ...
	def check_modified_date(self) -> Incomplete: ...
	def update_prevdoc_status(self) -> Incomplete: ...
	def update_status(self, status: Incomplete) -> Incomplete: ...
	def on_submit(self) -> Incomplete: ...
	def on_cancel(self) -> Incomplete: ...
	def update_status_updater(self) -> Incomplete: ...
	@staticmethod
	def get_sales_order_status_updater() -> Incomplete: ...
	def update_status_updater_if_from_pp(self) -> Incomplete: ...
	def update_delivered_qty_in_sales_order(self) -> Incomplete: ...
	def set_received_qty_to_zero_for_drop_ship_items(self) -> Incomplete: ...
	def has_drop_ship_item(self) -> Incomplete: ...
	def update_dropship_received_qty(self, data: list[dict]) -> Incomplete: ...
	def is_against_so(self) -> Incomplete: ...
	def is_against_pp(self) -> Incomplete: ...
	def update_reserved_qty_for_subcontract(self) -> Incomplete: ...
	def update_receiving_percentage(self) -> Incomplete: ...
	def set_service_items_for_finished_goods(self) -> Incomplete: ...
	def can_update_items(self) -> bool: ...
	def update_ordered_qty_in_so_for_removed_items(self, removed_items: Incomplete) -> Incomplete: ...
	def auto_create_subcontracting_order(self) -> Incomplete: ...
	def close_subcontracting_orders(self) -> Incomplete: ...

def item_last_purchase_rate(name: Incomplete, conversion_rate: Incomplete, item_code: Incomplete, conversion_factor: Incomplete = ...) -> Incomplete: ...
def close_or_unclose_purchase_orders(names: Incomplete, status: Incomplete) -> Incomplete: ...
def set_missing_values(source: Incomplete, target: Incomplete) -> Incomplete: ...
def is_unit_price_row(po_item: Incomplete, has_unit_price_items: Incomplete) -> bool: ...
def make_purchase_receipt(source_name: Incomplete, target_doc: Incomplete = ..., args: Incomplete = ...) -> Incomplete: ...
def make_purchase_invoice(source_name: Incomplete, target_doc: Incomplete = ..., args: Incomplete = ...) -> Incomplete: ...
def make_purchase_invoice_from_portal(purchase_order_name: Incomplete) -> Incomplete: ...
def get_mapped_purchase_invoice(source_name: Incomplete, target_doc: Incomplete = ..., ignore_permissions: Incomplete = ..., args: Incomplete = ...) -> Incomplete: ...
def get_list_context(context: Incomplete = ...) -> Incomplete: ...
def update_status(status: Incomplete, name: Incomplete) -> Incomplete: ...
def make_inter_company_sales_order(source_name: Incomplete, target_doc: Incomplete = ...) -> Incomplete: ...
def make_subcontracting_order(source_name: Incomplete, target_doc: Incomplete = ..., save: Incomplete = ..., submit: Incomplete = ..., notify: Incomplete = ...) -> Incomplete: ...
def is_po_fully_subcontracted(po_name: Incomplete) -> Incomplete: ...
def get_mapped_subcontracting_order(source_name: Incomplete, target_doc: Incomplete = ...) -> Incomplete: ...
def __getattr__(name: str) -> Incomplete: ...
