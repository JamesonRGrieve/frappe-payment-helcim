# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/desk/doctype/event_notifications/event_notifications.py (frappe v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class EventNotifications(Document):
	type: DF.Literal['Notification', 'Email'] | None
	before: DF.Int | None
	interval: DF.Data | None
	time: DF.Time | None
