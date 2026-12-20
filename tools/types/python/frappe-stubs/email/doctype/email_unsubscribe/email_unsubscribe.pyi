# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/email/doctype/email_unsubscribe/email_unsubscribe.py (frappe v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class EmailUnsubscribe(Document):
	email: DF.Data
	reference_doctype: DF.Link | None
	reference_name: DF.DynamicLink | None
	global_unsubscribe: DF.Check | None
