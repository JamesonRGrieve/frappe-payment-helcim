# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/crm_note/crm_note.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class CRMNote(Document):
	note: DF.TextEditor | None
	added_by: DF.Link | None
	added_on: DF.Datetime | None
