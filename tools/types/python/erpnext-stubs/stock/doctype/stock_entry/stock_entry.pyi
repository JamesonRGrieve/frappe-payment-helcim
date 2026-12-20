# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/stock_entry/stock_entry.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.controllers.stock_controller import StockController
from erpnext.controllers.subcontracting_inward_controller import SubcontractingInwardController
from erpnext.stock.doctype.landed_cost_taxes_and_charges.landed_cost_taxes_and_charges import LandedCostTaxesandCharges
from erpnext.stock.doctype.stock_entry_detail.stock_entry_detail import StockEntryDetail
from frappe.types import DF
class StockEntry(StockController, SubcontractingInwardController):
	add_to_transit: DF.Check
	additional_costs: DF.Table[LandedCostTaxesandCharges]
	address_display: DF.TextEditor | None
	amended_from: DF.Link | None
	apply_putaway_rule: DF.Check
	asset_repair: DF.Link | None
	bom_no: DF.Link | None
	company: DF.Link
	cost_center: DF.Link | None
	credit_note: DF.Link | None
	delivery_note_no: DF.Link | None
	fg_completed_qty: DF.Float
	from_bom: DF.Check
	from_warehouse: DF.Link | None
	inspection_required: DF.Check
	is_additional_transfer_entry: DF.Check
	is_opening: DF.Literal['No', 'Yes']
	is_return: DF.Check
	items: DF.Table[StockEntryDetail]
	job_card: DF.Link | None
	letter_head: DF.Link | None
	naming_series: DF.Data
	outgoing_stock_entry: DF.Link | None
	per_transferred: DF.Percent
	pick_list: DF.Link | None
	posting_date: DF.Date | None
	posting_time: DF.Time | None
	process_loss_percentage: DF.Percent
	process_loss_qty: DF.Float
	project: DF.Link | None
	purchase_order: DF.Link | None
	purchase_receipt_no: DF.Link | None
	purpose: DF.Literal['Material Issue', 'Material Receipt', 'Material Transfer', 'Material Transfer for Manufacture', 'Material Consumption for Manufacture', 'Manufacture', 'Repack', 'Send to Subcontractor', 'Disassemble', 'Receive from Customer', 'Return Raw Material to Customer', 'Subcontracting Delivery', 'Subcontracting Return']
	remarks: DF.Text | None
	sales_invoice_no: DF.Link | None
	scan_barcode: DF.Data | None
	select_print_heading: DF.Link | None
	set_posting_time: DF.Check
	source_address_display: DF.TextEditor | None
	source_stock_entry: DF.Link | None
	source_warehouse_address: DF.Link | None
	stock_entry_type: DF.Link
	subcontracting_inward_order: DF.Link | None
	subcontracting_order: DF.Link | None
	supplier: DF.Link | None
	supplier_address: DF.Link | None
	supplier_name: DF.Data | None
	target_address_display: DF.TextEditor | None
	target_warehouse_address: DF.Link | None
	to_warehouse: DF.Link | None
	total_additional_costs: DF.Currency
	total_amount: DF.Currency
	total_incoming_value: DF.Currency
	total_outgoing_value: DF.Currency
	use_multi_level_bom: DF.Check
	value_difference: DF.Currency
	work_order: DF.Link | None
	def validate(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
	def set_missing_values(self) -> None: ...
