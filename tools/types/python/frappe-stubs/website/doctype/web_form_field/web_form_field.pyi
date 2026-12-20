# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/doctype/web_form_field/web_form_field.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class WebFormField(Document):
	allow_read_on_all_link_options: DF.Check
	apply_user_permissions: DF.Check
	default: DF.Data | None
	depends_on: DF.Code | None
	description: DF.Text | None
	fieldname: DF.Literal[None]
	fieldtype: DF.Literal['Attach', 'Attach Image', 'Check', 'Currency', 'Color', 'Data', 'Date', 'Datetime', 'Duration', 'Float', 'HTML', 'Int', 'Link', 'Password', 'Phone', 'Rating', 'Select', 'Signature', 'Small Text', 'Text', 'Text Editor', 'Table', 'Time', 'Section Break', 'Column Break', 'Page Break']
	hidden: DF.Check
	label: DF.Data | None
	mandatory_depends_on: DF.Code | None
	max_length: DF.Int
	max_value: DF.Int
	options: DF.Text | None
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	placeholder: DF.Data | None
	precision: DF.Literal['', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
	read_only: DF.Check
	read_only_depends_on: DF.Code | None
	reqd: DF.Check
	show_in_filter: DF.Check
