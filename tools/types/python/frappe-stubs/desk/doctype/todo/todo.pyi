# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/desk/doctype/todo/todo.py (frappe v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class ToDo(Document):
	status: DF.Literal['Open', 'Closed', 'Cancelled'] | None
	priority: DF.Literal['High', 'Medium', 'Low'] | None
	color: DF.Color | None
	date: DF.Date | None
	description: DF.TextEditor
	reference_type: DF.Link | None
	reference_name: DF.DynamicLink | None
	role: DF.Link | None
	assigned_by: DF.Link | None
	assigned_by_full_name: DF.ReadOnly | None
	sender: DF.Data | None
	assignment_rule: DF.Link | None
	allocated_to: DF.Link | None
