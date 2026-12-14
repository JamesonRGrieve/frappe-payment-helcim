# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/email/__init__.py (frappe v16.62.2, MIT), drafted by AST and hand-typed. frappe.sendmail is
# sendmail (email/__init__.py:132); recipients, cc and bcc take one address, a comma-separated string or a list.
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Literal

from _typeshed import Incomplete

from frappe.email.doctype.email_queue.email_queue import EmailQueue

type _Addresses = str | Sequence[str] | None

def sendmail_to_system_managers(subject: str, content: str) -> None: ...
def get_contact_list(txt: str, page_length: int = ..., extra_filters: str | None = ...) -> list[dict]: ...
def get_recipient_avatars(emails: str) -> dict: ...
def get_system_managers() -> Incomplete: ...
def relink(name: str, reference_doctype: str | None = ..., reference_name: str | int | None = ...) -> Incomplete: ...
def get_communication_doctype(
	doctype: str, txt: str, searchfield: str, start: int, page_len: int, filters: str | list | dict
) -> Incomplete: ...
def sendmail(
	recipients: _Addresses = ...,
	sender: str = ...,
	subject: str = ...,
	message: str = ...,
	as_markdown: bool = ...,
	delayed: bool = ...,
	reference_doctype: str | None = ...,
	reference_name: str | int | None = ...,
	unsubscribe_method: str | None = ...,
	unsubscribe_params: Mapping[str, object] | None = ...,
	unsubscribe_message: str | None = ...,
	add_unsubscribe_link: bool | int = ...,
	attachments: Sequence[Mapping[str, object]] | None = ...,
	content: str | None = ...,
	doctype: str | None = ...,
	name: str | None = ...,
	reply_to: str | None = ...,
	queue_separately: bool = ...,
	cc: _Addresses = ...,
	bcc: _Addresses = ...,
	message_id: str | None = ...,
	in_reply_to: str | None = ...,
	send_after: datetime | str | int | None = ...,
	expose_recipients: Literal["header", "footer"] | None = ...,
	send_priority: int = ...,
	communication: str | None = ...,
	retry: int = ...,
	now: bool | None = ...,
	read_receipt: bool | int | None = ...,
	is_notification: bool = ...,
	inline_images: Sequence[Mapping[str, object]] | None = ...,
	template: str | None = ...,
	args: Mapping[str, object] | None = ...,
	header: str | Sequence[str] | None = ...,
	print_letterhead: bool = ...,
	with_container: bool = ...,
	email_read_tracker_url: str | None = ...,
	x_priority: Literal[1, 3, 5] = ...,
	email_headers: Mapping[str, str] | None = ...,
	raw_html: bool = ...,
	add_css: bool = ...,
	redact_message_after_send: bool = ...,
	wrapper: str | None = ...,
	auto_submitted: str | None = ...,
) -> EmailQueue | None: ...
