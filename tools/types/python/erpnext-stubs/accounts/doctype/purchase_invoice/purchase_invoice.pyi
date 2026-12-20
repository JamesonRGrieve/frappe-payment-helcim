# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/purchase_invoice/purchase_invoice.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Mapping
from frappe.model.document import Document
from erpnext.accounts.doctype.item_wise_tax_detail.item_wise_tax_detail import ItemWiseTaxDetail
from erpnext.accounts.doctype.payment_schedule.payment_schedule import PaymentSchedule
from erpnext.accounts.doctype.pricing_rule_detail.pricing_rule_detail import PricingRuleDetail
from erpnext.accounts.doctype.purchase_invoice_advance.purchase_invoice_advance import PurchaseInvoiceAdvance
from erpnext.accounts.doctype.purchase_invoice_item.purchase_invoice_item import PurchaseInvoiceItem
from erpnext.accounts.doctype.purchase_taxes_and_charges.purchase_taxes_and_charges import PurchaseTaxesandCharges
from erpnext.accounts.doctype.tax_withholding_entry.tax_withholding_entry import TaxWithholdingEntry
from erpnext.buying.doctype.purchase_receipt_item_supplied.purchase_receipt_item_supplied import PurchaseReceiptItemSupplied
from erpnext.controllers.buying_controller import BuyingController
from frappe.types import DF
class PurchaseInvoice(BuyingController):
	additional_discount_percentage: DF.Float
	address_display: DF.TextEditor | None
	advances: DF.Table[PurchaseInvoiceAdvance]
	against_expense_account: DF.SmallText | None
	allocate_advances_automatically: DF.Check
	amended_from: DF.Link | None
	apply_discount_on: DF.Literal['', 'Grand Total', 'Net Total']
	apply_tds: DF.Check
	auto_repeat: DF.Link | None
	base_discount_amount: DF.Currency
	base_grand_total: DF.Currency
	base_in_words: DF.Data | None
	base_net_total: DF.Currency
	base_paid_amount: DF.Currency
	base_rounded_total: DF.Currency
	base_rounding_adjustment: DF.Currency
	base_taxes_and_charges_added: DF.Currency
	base_taxes_and_charges_deducted: DF.Currency
	base_total: DF.Currency
	base_total_taxes_and_charges: DF.Currency
	base_write_off_amount: DF.Currency
	bill_date: DF.Date | None
	bill_no: DF.Data | None
	billing_address: DF.Link | None
	billing_address_display: DF.TextEditor | None
	buying_price_list: DF.Link | None
	cash_bank_account: DF.Link | None
	claimed_landed_cost_amount: DF.Currency
	clearance_date: DF.Date | None
	company: DF.Link | None
	contact_display: DF.SmallText | None
	contact_email: DF.SmallText | None
	contact_mobile: DF.SmallText | None
	contact_person: DF.Link | None
	conversion_rate: DF.Float
	cost_center: DF.Link | None
	credit_to: DF.Link
	currency: DF.Link | None
	disable_rounded_total: DF.Check
	discount_amount: DF.Currency
	dispatch_address: DF.Link | None
	dispatch_address_display: DF.TextEditor | None
	due_date: DF.Date | None
	from_date: DF.Date | None
	grand_total: DF.Currency
	group_same_items: DF.Check
	hold_comment: DF.SmallText | None
	ignore_default_payment_terms_template: DF.Check
	ignore_pricing_rule: DF.Check
	ignore_tax_withholding_threshold: DF.Check
	in_words: DF.Data | None
	incoterm: DF.Link | None
	inter_company_invoice_reference: DF.Link | None
	is_internal_supplier: DF.Check
	is_old_subcontracting_flow: DF.Check
	is_opening: DF.Literal['No', 'Yes']
	is_paid: DF.Check
	is_return: DF.Check
	is_subcontracted: DF.Check
	item_wise_tax_details: DF.Table[ItemWiseTaxDetail]
	items: DF.Table[PurchaseInvoiceItem]
	language: DF.Data | None
	letter_head: DF.Link | None
	mode_of_payment: DF.Link | None
	named_place: DF.Data | None
	naming_series: DF.Data
	net_total: DF.Currency
	on_hold: DF.Check
	only_include_allocated_payments: DF.Check
	other_charges_calculation: DF.TextEditor | None
	outstanding_amount: DF.Currency
	override_tax_withholding_entries: DF.Check
	paid_amount: DF.Currency
	party_account_currency: DF.Link | None
	payment_schedule: DF.Table[PaymentSchedule]
	payment_terms_template: DF.Link | None
	per_received: DF.Percent
	plc_conversion_rate: DF.Float
	posting_date: DF.Date
	posting_time: DF.Time | None
	price_list_currency: DF.Link | None
	pricing_rules: DF.Table[PricingRuleDetail]
	project: DF.Link | None
	rejected_warehouse: DF.Link | None
	release_date: DF.Date | None
	remarks: DF.SmallText | None
	represents_company: DF.Link | None
	return_against: DF.Link | None
	rounded_total: DF.Currency
	rounding_adjustment: DF.Currency
	scan_barcode: DF.Data | None
	select_print_heading: DF.Link | None
	sender: DF.Data | None
	set_from_warehouse: DF.Link | None
	set_posting_time: DF.Check
	set_warehouse: DF.Link | None
	shipping_address: DF.Link | None
	shipping_address_display: DF.TextEditor | None
	shipping_rule: DF.Link | None
	status: DF.Literal['', 'Draft', 'Return', 'Debit Note Issued', 'Submitted', 'Paid', 'Partly Paid', 'Unpaid', 'Overdue', 'Cancelled', 'Internal Transfer']
	subscription: DF.Link | None
	supplied_items: DF.Table[PurchaseReceiptItemSupplied]
	supplier: DF.Link
	supplier_address: DF.Link | None
	supplier_group: DF.Link | None
	supplier_name: DF.Data | None
	supplier_warehouse: DF.Link | None
	tax_category: DF.Link | None
	tax_id: DF.ReadOnly | None
	tax_withholding_entries: DF.Table[TaxWithholdingEntry]
	tax_withholding_group: DF.Link | None
	taxes: DF.Table[PurchaseTaxesandCharges]
	taxes_and_charges: DF.Link | None
	taxes_and_charges_added: DF.Currency
	taxes_and_charges_deducted: DF.Currency
	tc_name: DF.Link | None
	terms: DF.TextEditor | None
	title: DF.Data | None
	to_date: DF.Date | None
	total: DF.Currency
	total_advance: DF.Currency
	total_net_weight: DF.Float
	total_qty: DF.Float
	total_taxes_and_charges: DF.Currency
	unrealized_profit_loss_account: DF.Link | None
	update_billed_amount_in_purchase_order: DF.Check
	update_billed_amount_in_purchase_receipt: DF.Check
	update_outstanding_for_self: DF.Check
	update_stock: DF.Check
	use_company_roundoff_cost_center: DF.Check
	use_transaction_date_exchange_rate: DF.Check
	write_off_account: DF.Link | None
	write_off_amount: DF.Currency
	write_off_cost_center: DF.Link | None
	def validate(self) -> None: ...
	# purchase_invoice.py:502. Fills the payable account, due date and the other defaults left empty.
	def set_missing_values(self, for_validate: bool = ...) -> None: ...
	def before_submit(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_update_after_submit(self) -> None: ...
	def on_cancel(self) -> None: ...

# purchase_invoice.py:2338. The return (debit note) mapped from the invoice (make_return_doc, L.821): a new, unsaved
# Purchase Invoice with is_return set, or target_doc filled in.
def make_debit_note(source_name: str, target_doc: str | Mapping[str, object] | Document | None = ...) -> PurchaseInvoice: ...
