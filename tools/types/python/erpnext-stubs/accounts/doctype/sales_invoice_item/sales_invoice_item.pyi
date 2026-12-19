# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/accounts/doctype/sales_invoice_item/sales_invoice_item.py
# (erpnext v16.62.0, GPL-3.0) by its AST: its auto-generated field types, and every method and function as the
# source annotates it (Incomplete where it does not). Other module-level names come through __getattr__.
from typing import Any, Literal

from _typeshed import Incomplete

from frappe.model.document import Document
from frappe.types import DF

class SalesInvoiceItem(Document):
	actual_batch_qty: DF.Float
	actual_qty: DF.Float
	against_pick_list: DF.Link | None
	allow_zero_valuation_rate: DF.Check
	amount: DF.Currency
	apply_tds: DF.Check
	asset: DF.Link | None
	asset_gross_value: DF.Currency
	asset_value_after_depreciation: DF.Currency
	barcode: DF.Data | None
	base_amount: DF.Currency
	base_net_amount: DF.Currency
	base_net_rate: DF.Currency
	base_price_list_rate: DF.Currency
	base_rate: DF.Currency
	base_rate_with_margin: DF.Currency
	batch_no: DF.Link | None
	brand: DF.Data | None
	company_total_stock: DF.Float
	conversion_factor: DF.Float
	cost_center: DF.Link
	customer_item_code: DF.Data | None
	deferred_revenue_account: DF.Link | None
	delivered_by_supplier: DF.Check
	delivered_qty: DF.Float
	delivery_note: DF.Link | None
	description: DF.TextEditor | None
	discount_account: DF.Link | None
	discount_amount: DF.Currency
	discount_percentage: DF.Percent
	distributed_discount_amount: DF.Currency
	dn_detail: DF.Data | None
	enable_deferred_revenue: DF.Check
	expense_account: DF.Link | None
	finance_book: DF.Link | None
	grant_commission: DF.Check
	has_item_scanned: DF.Check
	image: DF.Attach | None
	income_account: DF.Link
	incoming_rate: DF.Currency
	is_fixed_asset: DF.Check
	is_free_item: DF.Check
	item_code: DF.Link | None
	item_group: DF.Link | None
	item_name: DF.Data
	item_tax_rate: DF.SmallText | None
	item_tax_template: DF.Link | None
	mapped_additional_discount_amount: DF.Currency
	margin_rate_or_amount: DF.Float
	margin_type: DF.Literal['', 'Percentage', 'Amount']
	net_amount: DF.Currency
	net_rate: DF.Currency
	page_break: DF.Check
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	pick_list_item: DF.Data | None
	pos_invoice: DF.Link | None
	pos_invoice_item: DF.Data | None
	price_list_rate: DF.Currency
	pricing_rules: DF.SmallText | None
	project: DF.Link | None
	purchase_order: DF.Link | None
	purchase_order_item: DF.Data | None
	qty: DF.Float
	quality_inspection: DF.Link | None
	rate: DF.Currency
	rate_with_margin: DF.Currency
	sales_invoice_item: DF.Data | None
	sales_order: DF.Link | None
	scio_detail: DF.Data | None
	serial_and_batch_bundle: DF.Link | None
	serial_no: DF.Text | None
	service_end_date: DF.Date | None
	service_start_date: DF.Date | None
	service_stop_date: DF.Date | None
	so_detail: DF.Data | None
	stock_qty: DF.Float
	stock_uom: DF.Link | None
	stock_uom_rate: DF.Currency
	target_warehouse: DF.Link | None
	tax_withholding_category: DF.Link | None
	total_weight: DF.Float
	uom: DF.Link
	use_serial_batch_fields: DF.Check
	warehouse: DF.Link | None
	weight_per_unit: DF.Float
	weight_uom: DF.Link | None
	def validate_cost_center(self, company: str) -> Incomplete: ...
	def set_actual_qty(self) -> Incomplete: ...
	def set_income_account_for_fixed_asset(self, company: str) -> Incomplete: ...

def __getattr__(name: str) -> Incomplete: ...
