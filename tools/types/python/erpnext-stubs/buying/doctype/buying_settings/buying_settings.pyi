# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/buying/doctype/buying_settings/buying_settings.py
# (erpnext v16.62.0, GPL-3.0) by its AST: its auto-generated field types, and every method and function as the
# source annotates it (Incomplete where it does not). Other module-level names come through __getattr__.
from typing import Any, Literal

from _typeshed import Incomplete

from frappe.model.document import Document
from frappe.types import DF

class BuyingSettings(Document):
	allow_multiple_items: DF.Check
	allow_negative_rates_for_items: DF.Check
	allow_zero_qty_in_purchase_order: DF.Check
	allow_zero_qty_in_request_for_quotation: DF.Check
	allow_zero_qty_in_supplier_quotation: DF.Check
	auto_create_purchase_receipt: DF.Check
	auto_create_subcontracting_order: DF.Check
	backflush_raw_materials_of_subcontract_based_on: DF.Literal['BOM', 'Material Transferred for Subcontract']
	bill_for_rejected_quantity_in_purchase_invoice: DF.Check
	blanket_order_allowance: DF.Float
	buying_price_list: DF.Link | None
	disable_last_purchase_rate: DF.Check
	fixed_email: DF.Link | None
	maintain_same_rate: DF.Check
	maintain_same_rate_action: DF.Literal['Stop', 'Warn']
	over_order_allowance: DF.Float
	over_transfer_allowance: DF.Float
	po_required: DF.Literal['No', 'Yes']
	pr_required: DF.Literal['No', 'Yes']
	project_update_frequency: DF.Literal['Each Transaction', 'Manual']
	role_to_override_stop_action: DF.Link | None
	set_landed_cost_based_on_purchase_invoice_rate: DF.Check
	set_valuation_rate_for_rejected_materials: DF.Check
	show_pay_button: DF.Check
	supp_master_name: DF.Literal['Supplier Name', 'Naming Series', 'Auto Name']
	supplier_group: DF.Link | None
	use_transaction_date_exchange_rate: DF.Check
	validate_consumed_qty: DF.Check
	def validate(self) -> Incomplete: ...
	def before_save(self) -> Incomplete: ...
	def check_maintain_same_rate(self) -> Incomplete: ...

def is_rejected_material_valued(voucher_type: str, voucher_detail_no: str | None = ...) -> bool: ...
def is_material_from_in_transit_warehouse(voucher_type: str, voucher_detail_no: str | None) -> bool: ...
def bills_rejected_quantity(doc: Incomplete) -> bool: ...
def __getattr__(name: str) -> Incomplete: ...
