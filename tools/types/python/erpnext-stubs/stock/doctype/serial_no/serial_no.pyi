# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/serial_no/serial_no.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.controllers.stock_controller import StockController
from frappe.types import DF
class SerialNo(StockController):
	amc_expiry_date: DF.Date | None
	asset: DF.Link | None
	asset_status: DF.Literal['', 'Issue', 'Receipt', 'Transfer']
	batch_no: DF.Link | None
	brand: DF.Link | None
	company: DF.Link
	customer: DF.Link | None
	description: DF.Text | None
	employee: DF.Link | None
	item_code: DF.Link
	item_group: DF.Link | None
	item_name: DF.Data | None
	location: DF.Link | None
	maintenance_status: DF.Literal['', 'Under Warranty', 'Out of Warranty', 'Under AMC', 'Out of AMC']
	posting_date: DF.Date | None
	purchase_rate: DF.Float
	reference_doctype: DF.Link | None
	reference_name: DF.DynamicLink | None
	serial_no: DF.Data
	status: DF.Literal['', 'Active', 'Inactive', 'Consumed', 'Delivered', 'Expired']
	warehouse: DF.Link | None
	warranty_expiry_date: DF.Date | None
	warranty_period: DF.Int
	work_order: DF.Link | None
	def validate(self) -> None: ...
