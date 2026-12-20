# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/core/doctype/communication/communication.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.core.doctype.communication.mixins import CommunicationEmailMixin
from frappe.core.doctype.communication_link.communication_link import CommunicationLink
from frappe.model.document import Document
from frappe.types import DF
class Communication(Document, CommunicationEmailMixin):
	_user_tags: DF.Data | None
	bcc: DF.Code | None
	cc: DF.Code | None
	communication_date: DF.Datetime | None
	communication_medium: DF.Literal['', 'Email', 'Chat', 'Phone', 'SMS', 'Event', 'Meeting', 'Visit', 'Other']
	communication_type: DF.Literal['Communication', 'Automated Message']
	content: DF.TextEditor | None
	delivery_status: DF.Literal['', 'Sent', 'Bounced', 'Opened', 'Marked As Spam', 'Rejected', 'Delayed', 'Soft-Bounced', 'Clicked', 'Recipient Unsubscribed', 'Error', 'Expired', 'Sending', 'Read', 'Scheduled']
	email_account: DF.Link | None
	email_status: DF.Literal['Open', 'Spam', 'Trash']
	email_template: DF.Link | None
	has_attachment: DF.Check
	imap_folder: DF.Data | None
	in_reply_to: DF.Link | None
	message_id: DF.SmallText | None
	phone_no: DF.Data | None
	read_by_recipient: DF.Check
	read_by_recipient_on: DF.Datetime | None
	read_receipt: DF.Check
	recipients: DF.Code | None
	reference_doctype: DF.Link | None
	reference_name: DF.DynamicLink | None
	reference_owner: DF.ReadOnly | None
	seen: DF.Check
	send_after: DF.Datetime | None
	sender: DF.Data | None
	sender_full_name: DF.Data | None
	sent_or_received: DF.Literal['Sent', 'Received']
	status: DF.Literal['Open', 'Replied', 'Closed', 'Linked']
	subject: DF.SmallText
	text_content: DF.Code | None
	timeline_links: DF.Table[CommunicationLink]
	uid: DF.Int
	unread_notification_sent: DF.Check
	user: DF.Link | None
	def validate(self) -> None: ...
	def set_status(self) -> None: ...
	@classmethod
	def find(cls, name: str, ignore_error: bool = ...) -> Communication: ...
	def remove_link(self, link_doctype: str, link_name: str, autosave: bool = ..., ignore_permissions: bool = ...) -> None: ...
