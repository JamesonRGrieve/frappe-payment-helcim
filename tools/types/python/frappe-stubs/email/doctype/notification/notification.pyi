# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/email/doctype/notification/notification.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Mapping
from frappe.email.doctype.notification_recipient.notification_recipient import NotificationRecipient
from frappe.model.document import Document
from frappe.types import DF
class Notification(Document):
	attach_files: DF.Literal['', 'From Field', 'All']
	attach_print: DF.Check
	channel: DF.Literal['Email', 'Slack', 'System Notification', 'SMS']
	condition: DF.Code | None
	condition_type: DF.Literal['Python', 'Filters']
	date_changed: DF.Literal[None]
	datetime_changed: DF.Literal[None]
	datetime_last_run: DF.Datetime | None
	days_in_advance: DF.Int
	document_type: DF.Link
	email_template: DF.Link | None
	enabled: DF.Check
	event: DF.Literal['', 'New', 'Save', 'Submit', 'Cancel', 'Days After', 'Days Before', 'Minutes After', 'Minutes Before', 'Value Change', 'Method', 'Custom']
	filters: DF.Code | None
	from_attach_field: DF.Literal[None]
	is_standard: DF.Check
	message: DF.Code | None
	message_type: DF.Literal['Markdown', 'HTML', 'Plain Text']
	method: DF.Data | None
	minutes_offset: DF.Int
	module: DF.Link | None
	notification_type: DF.Link | None
	print_format: DF.Link | None
	property_value: DF.Data | None
	recipients: DF.Table[NotificationRecipient]
	send_system_notification: DF.Check
	send_to_all_assignees: DF.Check
	sender: DF.Link | None
	sender_email: DF.Data | None
	set_property_after_alert: DF.Literal[None]
	slack_webhook_url: DF.Link | None
	subject: DF.Data | None
	value_changed: DF.Literal[None]
	def validate(self) -> None: ...
	def clear_cache(self) -> None: ...
	def validate_filters(self) -> None: ...
	def send(self, doc: Document) -> None: ...
	# notification.py:472. Creates the Notification Log entries for the rule's recipients (nothing if it has none).
	def create_system_notification(self, doc: Document, context: Mapping[str, object], template_content: Mapping[str, str] | None = ...) -> None: ...
	def send_notification_by_channel(self, doc: Document, context: Mapping[str, object]) -> None: ...
