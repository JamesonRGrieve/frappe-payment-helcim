# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/item_quality_inspection_parameter/item_quality_inspection_parameter.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class ItemQualityInspectionParameter(Document):
	specification: DF.Link
	value: DF.Data | None
	acceptance_formula: DF.Code | None
	formula_based_criteria: DF.Check | None
	min_value: DF.Float | None
	max_value: DF.Float | None
	numeric: DF.Check | None
	parameter_group: DF.Link | None
