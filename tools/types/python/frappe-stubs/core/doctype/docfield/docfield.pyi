# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/core/doctype/docfield/docfield.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class DocField(Document):
	alignment: DF.Literal['', 'Left', 'Center', 'Right']
	allow_bulk_edit: DF.Check
	allow_in_quick_entry: DF.Check
	allow_on_submit: DF.Check
	bold: DF.Check
	button_color: DF.Literal['', 'Default', 'Primary', 'Info', 'Success', 'Warning', 'Danger']
	collapsible: DF.Check
	collapsible_depends_on: DF.Code | None
	columns: DF.Int
	default: DF.SmallText | None
	depends_on: DF.Code | None
	description: DF.SmallText | None
	documentation_url: DF.Data | None
	fetch_from: DF.SmallText | None
	fetch_if_empty: DF.Check
	# str, not the generated "Data | None": a field of a loaded Meta always has a fieldname (the docfield JSON just does not mark it reqd).
	fieldname: str
	fieldtype: DF.Literal['Autocomplete', 'Attach', 'Attach Image', 'Attachment Gallery', 'Barcode', 'Button', 'Check', 'Code', 'Color', 'Column Break', 'Currency', 'Data', 'Date', 'Datetime', 'Duration', 'Dynamic Link', 'Float', 'Fold', 'Geolocation', 'Heading', 'HTML', 'HTML Editor', 'Icon', 'Image', 'Int', 'JSON', 'Link', 'Long Text', 'Markdown Editor', 'Password', 'Percent', 'Phone', 'Read Only', 'Rating', 'Section Break', 'Select', 'Signature', 'Small Text', 'Tab Break', 'Table', 'Table MultiSelect', 'Text', 'Text Editor', 'Time', 'Vue Component']
	hidden: DF.Check
	hide_border: DF.Check
	hide_days: DF.Check
	hide_seconds: DF.Check
	ignore_user_permissions: DF.Check
	ignore_xss_filter: DF.Check
	in_filter: DF.Check
	in_global_search: DF.Check
	in_import_template: DF.Check
	in_list_view: DF.Check
	in_preview: DF.Check
	in_standard_filter: DF.Check
	is_virtual: DF.Check
	label: DF.Data | None
	length: DF.Int
	link_filters: DF.JSON | None
	make_attachment_public: DF.Check
	mandatory_depends_on: DF.Code | None
	mask: DF.Check
	max_height: DF.Data | None
	no_copy: DF.Check
	non_negative: DF.Check
	not_nullable: DF.Check
	oldfieldname: DF.Data | None
	oldfieldtype: DF.Data | None
	options: DF.SmallText | None
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	permlevel: DF.Int
	placeholder: DF.Data | None
	precision: DF.Literal['', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
	print_hide: DF.Check
	print_hide_if_no_value: DF.Check
	print_width: DF.Data | None
	read_only: DF.Check
	read_only_depends_on: DF.Code | None
	remember_last_selected_value: DF.Check
	report_hide: DF.Check
	reqd: DF.Check
	search_index: DF.Check
	set_only_once: DF.Check
	show_dashboard: DF.Check
	show_description_on_click: DF.Check
	show_on_timeline: DF.Check
	sort_options: DF.Check
	sticky: DF.Check
	translatable: DF.Check
	unique: DF.Check
	width: DF.Data | None
