# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/selling/doctype/selling_settings/selling_settings.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class SellingSettings(Document):
	allow_against_multiple_purchase_orders: DF.Check
	allow_delivery_of_overproduced_qty: DF.Check
	allow_multiple_items: DF.Check
	allow_negative_rates_for_items: DF.Check
	allow_sales_order_creation_for_expired_quotation: DF.Check
	allow_zero_qty_in_quotation: DF.Check
	allow_zero_qty_in_sales_order: DF.Check
	blanket_order_allowance: DF.Float
	cust_master_name: DF.Literal['Customer Name', 'Naming Series', 'Auto Name']
	customer_group: DF.Link | None
	default_proforma_print_format: DF.Link | None
	deliver_secondary_items: DF.Check
	dn_required: DF.Literal['No', 'Yes']
	dont_reserve_sales_order_qty_on_sales_return: DF.Check
	editable_bundle_item_rates: DF.Check
	editable_price_list_rate: DF.Check
	enable_cutoff_date_on_bulk_delivery_note_creation: DF.Check
	enable_discount_accounting: DF.Check
	enable_proforma_invoice: DF.Check
	enable_tracking_sales_commissions: DF.Check
	enable_utm: DF.Check
	fallback_to_default_price_list: DF.Check
	hide_tax_id: DF.Check
	maintain_same_rate_action: DF.Literal['Stop', 'Warn']
	maintain_same_sales_rate: DF.Check
	proforma_email_template: DF.Link | None
	role_to_override_stop_action: DF.Link | None
	sales_update_frequency: DF.Literal['Monthly', 'Each Transaction', 'Daily']
	selling_price_list: DF.Link | None
	set_zero_rate_for_expired_batch: DF.Check
	so_required: DF.Literal['No', 'Yes']
	territory: DF.Link | None
	use_legacy_js_reactivity: DF.Check
	validate_selling_price: DF.Check
	def validate(self) -> None: ...
