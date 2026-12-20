# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/email/doctype/email_template/email_template.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations where it has them.
from collections.abc import Mapping
from frappe.model.document import Document
from frappe.types import DF
class EmailTemplate(Document):
	response: DF.TextEditor | None
	response_html: DF.Code | None
	subject: DF.Data
	use_html: DF.Check
	def get_formatted_subject(self, doc: Mapping[str, object] | Document) -> str: ...
	def get_formatted_response(self, doc: Mapping[str, object] | Document) -> str: ...
	def get_formatted_email(self, doc: str | Mapping[str, object] | Document, sender: str | None = ...) -> dict[str, str]: ...
