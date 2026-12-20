# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/item/item.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.stock.doctype.company_restriction.company_restriction import CompanyRestriction
from erpnext.stock.doctype.item_barcode.item_barcode import ItemBarcode
from erpnext.stock.doctype.item_customer_detail.item_customer_detail import ItemCustomerDetail
from erpnext.stock.doctype.item_default.item_default import ItemDefault
from erpnext.stock.doctype.item_reorder.item_reorder import ItemReorder
from erpnext.stock.doctype.item_supplier.item_supplier import ItemSupplier
from erpnext.stock.doctype.item_tax.item_tax import ItemTax
from erpnext.stock.doctype.item_variant_attribute.item_variant_attribute import ItemVariantAttribute
from erpnext.stock.doctype.uom_conversion_detail.uom_conversion_detail import UOMConversionDetail
from frappe.model.document import Document
from frappe.types import DF
class Item(Document):
	allow_alternative_item: DF.Check
	allow_negative_stock: DF.Check
	allowed_companies: DF.TableMultiSelect[CompanyRestriction]
	asset_category: DF.Link | None
	asset_naming_series: DF.Data
	attributes: DF.Table[ItemVariantAttribute]
	auto_create_assets: DF.Check
	barcodes: DF.Table[ItemBarcode]
	batch_number_series: DF.Data | None
	brand: DF.Link | None
	country_of_origin: DF.Link | None
	create_new_batch: DF.Check
	customer_code: DF.SmallText | None
	customer_items: DF.Table[ItemCustomerDetail]
	customs_tariff_number: DF.Link | None
	default_bom: DF.Link | None
	default_item_manufacturer: DF.Link | None
	default_manufacturer_part_no: DF.Data | None
	default_material_request_type: DF.Literal['Purchase', 'Material Transfer', 'Material Issue', 'Manufacture', 'Customer Provided']
	delivered_by_supplier: DF.Check
	description: DF.TextEditor | None
	disabled: DF.Check
	enable_deferred_expense: DF.Check
	enable_deferred_revenue: DF.Check
	end_of_life: DF.Date | None
	grant_commission: DF.Check
	has_batch_no: DF.Check
	has_expiry_date: DF.Check
	has_serial_no: DF.Check
	has_variants: DF.Check
	image: DF.AttachImage | None
	include_item_in_manufacturing: DF.Check
	inspection_required_before_delivery: DF.Check
	inspection_required_before_purchase: DF.Check
	is_customer_provided_item: DF.Check
	is_fixed_asset: DF.Check
	is_grouped_asset: DF.Check
	is_purchase_item: DF.Check
	is_sales_item: DF.Check
	is_stock_item: DF.Check
	is_sub_contracted_item: DF.Check
	item_code: DF.Data
	item_defaults: DF.Table[ItemDefault]
	item_group: DF.Link
	item_name: DF.Data | None
	last_purchase_rate: DF.Float
	lead_time_days: DF.Int
	max_discount: DF.Float
	min_order_qty: DF.Float
	naming_series: DF.Data
	no_of_months: DF.Int
	no_of_months_exp: DF.Int
	opening_stock: DF.Float
	over_billing_allowance: DF.Float
	over_delivery_receipt_allowance: DF.Float
	purchase_tax_withholding_category: DF.Link | None
	purchase_uom: DF.Link | None
	quality_inspection_template: DF.Link | None
	reorder_levels: DF.Table[ItemReorder]
	retain_sample: DF.Check
	restrict_to_companies: DF.Check
	safety_stock: DF.Float
	sales_tax_withholding_category: DF.Link | None
	sales_uom: DF.Link | None
	sample_quantity: DF.Int
	serial_no_series: DF.Data | None
	shelf_life_in_days: DF.Int
	standard_rate: DF.Currency
	stock_uom: DF.Link
	supplier_items: DF.Table[ItemSupplier]
	taxes: DF.Table[ItemTax]
	total_projected_qty: DF.Float
	uoms: DF.Table[UOMConversionDetail]
	use_serial_no_wise_valuation: DF.Check
	valuation_method: DF.Literal['', 'FIFO', 'Moving Average', 'LIFO', 'Standard Cost']
	valuation_rate: DF.Currency
	variant_based_on: DF.Literal['Item Attribute', 'Manufacturer']
	variant_of: DF.Link | None
	warranty_period: DF.Data | None
	weight_per_unit: DF.Float
	weight_uom: DF.Link | None
	def validate(self) -> None: ...
	def update_item_price(self) -> None: ...

# item.py:1730. The conversion factor from uom to stock_uom: 1.0 when they are the same, else found directly, by inverse, or
# through a shared UOM. None when no conversion exists (the function falls off its end).
def get_uom_conv_factor(uom: str | None, stock_uom: str | None) -> float | None: ...
