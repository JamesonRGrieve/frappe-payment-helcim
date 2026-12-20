# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/quality_inspection/quality_inspection.py (erpnext v16, field types only from its doctype JSON).
from erpnext.stock.doctype.quality_inspection_reading.quality_inspection_reading import QualityInspectionReading
from frappe.model.document import Document
from frappe.types import DF
class QualityInspection(Document):
	naming_series: DF.Literal['MAT-QA-.YYYY.-']
	report_date: DF.Date
	inspection_type: DF.Literal['', 'Incoming', 'Outgoing', 'In Process']
	reference_type: DF.Literal['', 'Purchase Receipt', 'Purchase Invoice', 'Subcontracting Receipt', 'Delivery Note', 'Sales Invoice', 'Stock Entry', 'Job Card']
	reference_name: DF.DynamicLink
	item_code: DF.Link
	item_serial_no: DF.Link | None
	batch_no: DF.Link | None
	sample_size: DF.Float
	item_name: DF.Data | None
	description: DF.SmallText | None
	inspected_by: DF.Link
	verified_by: DF.Data | None
	bom_no: DF.Link | None
	remarks: DF.Text | None
	amended_from: DF.Link | None
	quality_inspection_template: DF.Link | None
	readings: DF.Table[QualityInspectionReading]
	status: DF.Literal['', 'Accepted', 'Rejected', 'Cancelled']
	manual_inspection: DF.Check | None
	child_row_reference: DF.Data | None
	company: DF.Link | None
	letter_head: DF.Link | None
