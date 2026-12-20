# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/doctype/web_form_list_column/web_form_list_column.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class WebFormListColumn(Document):
	fieldname: DF.Literal[None]
	fieldtype: DF.Data | None
	label: DF.Data | None
	name: DF.Int | None
	options: DF.Text | None
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
