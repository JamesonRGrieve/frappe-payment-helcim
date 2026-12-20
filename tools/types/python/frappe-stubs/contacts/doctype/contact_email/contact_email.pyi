# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/contacts/doctype/contact_email/contact_email.py (frappe v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class ContactEmail(Document):
	email_id: DF.Data
	is_primary: DF.Check | None
