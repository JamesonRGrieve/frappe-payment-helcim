# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/doctype/web_form/web_form.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Mapping
from frappe.model.document import Document
from frappe.types import DF, _dict
from frappe.website.doctype.web_form_field.web_form_field import WebFormField
from frappe.website.doctype.web_form_list_column.web_form_list_column import WebFormListColumn
from frappe.website.website_generator import WebsiteGenerator
# web_form.py:924. Saves the submitted data (a JSON string or a mapping) as the web form's document and returns it.
def accept(web_form: str, data: str | Mapping[str, object], web_form_request_key: str | None = ...) -> Document: ...
class WebForm(WebsiteGenerator):
	allow_comments: DF.Check
	allow_delete: DF.Check
	allow_edit: DF.Check
	allow_incomplete: DF.Check
	allow_multiple: DF.Check
	allow_print: DF.Check
	allowed_embedding_domains: DF.SmallText | None
	anonymous: DF.Check
	apply_document_permissions: DF.Check
	banner_image: DF.AttachImage | None
	breadcrumbs: DF.Code | None
	button_label: DF.Data | None
	client_script: DF.Code | None
	condition_json: DF.JSON | None
	custom_css: DF.Code | None
	doc_type: DF.Link
	dynamic_filters_json: DF.JSON | None
	hide_footer: DF.Check
	hide_navbar: DF.Check
	introduction_text: DF.TextEditor | None
	is_standard: DF.Check
	key_required: DF.Check
	list_columns: DF.Table[WebFormListColumn]
	list_title: DF.Data | None
	login_required: DF.Check
	max_attachment_size: DF.Int
	meta_description: DF.SmallText | None
	meta_image: DF.AttachImage | None
	meta_title: DF.Data | None
	module: DF.Link | None
	print_format: DF.Link | None
	published: DF.Check
	route: DF.Data | None
	show_attachments: DF.Check
	show_list: DF.Check
	show_sidebar: DF.Check
	success_message: DF.Text | None
	success_title: DF.Data | None
	success_url: DF.Data | None
	title: DF.Data
	web_form_fields: DF.Table[WebFormField]
	website_sidebar: DF.Link | None
	def validate(self) -> None: ...
	def clear_cache(self) -> None: ...
	def get_context(self, context: _dict[str, object]) -> None: ...
