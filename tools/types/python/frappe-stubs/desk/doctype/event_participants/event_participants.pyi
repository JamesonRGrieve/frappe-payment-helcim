# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/desk/doctype/event_participants/event_participants.py (frappe v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class EventParticipants(Document):
	reference_doctype: DF.Link
	reference_docname: DF.DynamicLink
	email: DF.Data | None
	attending: DF.Literal['', 'Yes', 'No', 'Maybe'] | None
