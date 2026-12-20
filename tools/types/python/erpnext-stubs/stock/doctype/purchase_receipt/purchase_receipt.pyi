# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/purchase_receipt/purchase_receipt.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.item_wise_tax_detail.item_wise_tax_detail import ItemWiseTaxDetail
from erpnext.accounts.doctype.pricing_rule_detail.pricing_rule_detail import PricingRuleDetail
from erpnext.accounts.doctype.purchase_taxes_and_charges.purchase_taxes_and_charges import PurchaseTaxesandCharges
from erpnext.buying.doctype.purchase_receipt_item_supplied.purchase_receipt_item_supplied import PurchaseReceiptItemSupplied
from erpnext.controllers.buying_controller import BuyingController
from erpnext.stock.doctype.purchase_receipt_item.purchase_receipt_item import PurchaseReceiptItem
from frappe.types import DF
class PurchaseReceipt(BuyingController):
	additional_discount_percentage: DF.Float
	address_display: DF.TextEditor | None
	amended_from: DF.Link | None
	apply_discount_on: DF.Literal['', 'Grand Total', 'Net Total']
	apply_putaway_rule: DF.Check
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
	disable_rounded_total: DF.Check
	discount_amount: DF.Currency
	dispatch_address: DF.Link | None
	dispatch_address_display: DF.TextEditor | None
	grand_total: DF.Currency
	group_same_items: DF.Check
	ignore_pricing_rule: DF.Check
	in_words: DF.Data | None
	incoterm: DF.Link | None
	instructions: DF.SmallText | None
	inter_company_reference: DF.Link | None
	is_internal_supplier: DF.Check
	is_old_subcontracting_flow: DF.Check
	is_return: DF.Check
	is_subcontracted: DF.Check
	item_wise_tax_details: DF.Table[ItemWiseTaxDetail]
	items: DF.Table[PurchaseReceiptItem]
	language: DF.Data | None
	letter_head: DF.Link | None
	lr_date: DF.Date | None
	lr_no: DF.Data | None
	named_place: DF.Data | None
	naming_series: DF.Data
	net_total: DF.Currency
	other_charges_calculation: DF.TextEditor | None
	per_billed: DF.Percent
	per_returned: DF.Percent
	plc_conversion_rate: DF.Float
	posting_date: DF.Date
	posting_time: DF.Time
	price_list_currency: DF.Link | None
	pricing_rules: DF.Table[PricingRuleDetail]
	project: DF.Link | None
	range: DF.Data | None
	rejected_warehouse: DF.Link | None
	remarks: DF.SmallText | None
	represents_company: DF.Link | None
	return_against: DF.Link | None
	rounded_total: DF.Currency
	rounding_adjustment: DF.Currency
	scan_barcode: DF.Data | None
	select_print_heading: DF.Link | None
	set_from_warehouse: DF.Link | None
	set_posting_time: DF.Check
	set_warehouse: DF.Link | None
	shipping_address: DF.Link | None
	shipping_address_display: DF.TextEditor | None
	shipping_rule: DF.Link | None
	status: DF.Literal['', 'Draft', 'Partly Billed', 'To Bill', 'Completed', 'Return', 'Return Issued', 'Cancelled', 'Closed']
	subcontracting_receipt: DF.Link | None
	supplied_items: DF.Table[PurchaseReceiptItemSupplied]
	supplier: DF.Link
	supplier_address: DF.Link | None
	supplier_delivery_note: DF.Data | None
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
	total: DF.Currency
	total_net_weight: DF.Float
	total_qty: DF.Float
	total_taxes_and_charges: DF.Currency
	transporter_name: DF.Data | None
	use_transaction_date_exchange_rate: DF.Check
	def validate(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
