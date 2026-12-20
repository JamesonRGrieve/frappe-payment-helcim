# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/stock_settings/stock_settings.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class StockSettings(Document):
	action_if_quality_inspection_is_not_submitted: DF.Literal['Stop', 'Warn']
	action_if_quality_inspection_is_rejected: DF.Literal['Stop', 'Warn']
	allow_existing_serial_no: DF.Check
	allow_internal_transfer_at_arms_length_price: DF.Check
	allow_negative_stock: DF.Check
	allow_negative_stock_for_batch: DF.Check
	allow_partial_reservation: DF.Check
	allow_to_edit_stock_uom_qty_for_purchase: DF.Check
	allow_to_edit_stock_uom_qty_for_sales: DF.Check
	allow_to_edit_stock_uom_qty_for_stock_entry: DF.Check
	allow_to_make_quality_inspection_after_purchase_or_delivery: DF.Check
	allow_uom_with_conversion_rate_defined_in_item: DF.Check
	auto_create_serial_and_batch_bundle_for_outward: DF.Check
	auto_indent: DF.Check
	auto_insert_price_list_rate_if_missing: DF.Check
	auto_map_raw_materials_to_finished_goods: DF.Check
	auto_reserve_serial_and_batch: DF.Check
	auto_reserve_stock: DF.Check
	auto_reserve_stock_for_sales_order_on_purchase: DF.Check
	clean_description_html: DF.Check
	disable_serial_no_and_batch_selector: DF.Check
	do_not_update_serial_batch_on_creation_of_auto_bundle: DF.Check
	do_not_use_batchwise_valuation: DF.Check
	enable_serial_and_batch_no_for_item: DF.Check
	enable_stock_reservation: DF.Check
	item_group: DF.Link | None
	item_naming_by: DF.Literal['Item Code', 'Naming Series']
	mr_qty_allowance: DF.Float
	naming_series_prefix: DF.Data | None
	over_delivery_receipt_allowance: DF.Float
	over_picking_allowance: DF.Percent
	pick_serial_and_batch_based_on: DF.Literal['FIFO', 'LIFO', 'Expiry']
	reorder_email_notify: DF.Check
	role_allowed_to_create_edit_back_dated_transactions: DF.Link | None
	role_allowed_to_over_deliver_receive: DF.Link | None
	set_serial_and_batch_bundle_naming_based_on_naming_series: DF.Check
	show_barcode_field: DF.Check
	stock_auth_role: DF.Link | None
	stock_frozen_upto: DF.Date | None
	stock_frozen_upto_days: DF.Int
	stock_uom: DF.Link | None
	update_existing_price_list_rate: DF.Check
	update_price_list_based_on: DF.Literal['Rate', 'Price List Rate']
	use_naming_series: DF.Check
	use_serial_batch_fields: DF.Check
	validate_material_transfer_warehouses: DF.Check
	valuation_method: DF.Literal['FIFO', 'Moving Average', 'LIFO', 'Standard Cost']
	def validate(self) -> None: ...
