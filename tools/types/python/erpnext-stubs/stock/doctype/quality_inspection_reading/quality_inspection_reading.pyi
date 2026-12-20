# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/quality_inspection_reading/quality_inspection_reading.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class QualityInspectionReading(Document):
	specification: DF.Link
	value: DF.Data | None
	reading_1: DF.Data | None
	reading_2: DF.Data | None
	reading_3: DF.Data | None
	reading_4: DF.Data | None
	reading_5: DF.Data | None
	reading_6: DF.Data | None
	reading_7: DF.Data | None
	reading_8: DF.Data | None
	reading_9: DF.Data | None
	reading_10: DF.Data | None
	status: DF.Literal['', 'Accepted', 'Rejected'] | None
	acceptance_formula: DF.Code | None
	formula_based_criteria: DF.Check | None
	min_value: DF.Float | None
	max_value: DF.Float | None
	reading_value: DF.Data | None
	manual_inspection: DF.Check | None
	numeric: DF.Check | None
	parameter_group: DF.Link | None
