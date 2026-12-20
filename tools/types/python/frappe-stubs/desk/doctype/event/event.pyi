# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/desk/doctype/event/event.py (frappe v16, field types only from its doctype JSON).
from frappe.core.doctype.dynamic_link.dynamic_link import DynamicLink
from frappe.desk.doctype.event_notifications.event_notifications import EventNotifications
from frappe.desk.doctype.event_participants.event_participants import EventParticipants
from frappe.model.document import Document
from frappe.types import DF
class Event(Document):
	subject: DF.SmallText
	event_category: DF.Literal['Event', 'Meeting', 'Call', 'Sent/Received Email', 'Other'] | None
	event_type: DF.Literal['Private', 'Public']
	send_reminder: DF.Check | None
	repeat_this_event: DF.Check | None
	starts_on: DF.Datetime
	ends_on: DF.Datetime | None
	all_day: DF.Check | None
	repeat_on: DF.Literal['', 'Daily', 'Weekly', 'Monthly', 'Quarterly', 'Half Yearly', 'Yearly'] | None
	repeat_till: DF.Date | None
	monday: DF.Check | None
	tuesday: DF.Check | None
	wednesday: DF.Check | None
	thursday: DF.Check | None
	friday: DF.Check | None
	saturday: DF.Check | None
	sunday: DF.Check | None
	color: DF.Color | None
	description: DF.TextEditor | None
	event_participants: DF.Table[EventParticipants]
	status: DF.Literal['Open', 'Completed', 'Closed', 'Cancelled'] | None
	google_calendar_id: DF.Data | None
	google_calendar_event_id: DF.Data | None
	sync_with_google_calendar: DF.Check | None
	google_calendar: DF.Link | None
	pulled_from_google_calendar: DF.Check | None
	sender: DF.Data | None
	add_video_conferencing: DF.Check | None
	google_meet_link: DF.SmallText | None
	links: DF.Table[DynamicLink]
	reference_doctype: DF.Link | None
	reference_docname: DF.DynamicLink | None
	notifications: DF.Table[EventNotifications]
	location: DF.Data | None
	attending: DF.Literal['', 'Yes', 'No', 'Maybe'] | None
