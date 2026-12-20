# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/core/doctype/communication/email.py (frappe v16.62.2, MIT): make (email.py:33), whose
# annotations are the source's, whose open-ended dict and kwargs values are object.
from datetime import datetime

def make(
	doctype: str | None = ...,
	name: str | int | None = ...,
	content: str | None = ...,
	subject: str | None = ...,
	sent_or_received: str = ...,
	sender: str | None = ...,
	sender_full_name: str | None = ...,
	recipients: str | list[str] | None = ...,
	communication_medium: str = ...,
	send_email: str | bool | int = ...,
	print_html: str | None = ...,
	print_format: str | None = ...,
	attachments: str | list[str | dict[str, object]] | None = ...,
	send_me_a_copy: str | int | bool = ...,
	cc: str | list[str] | None = ...,
	bcc: str | list[str] | None = ...,
	read_receipt: str | int | bool | None = ...,
	print_letterhead: int | bool = ...,
	letterhead: str | None = ...,
	email_template: str | None = ...,
	communication_type: str | None = ...,
	send_after: str | datetime | None = ...,
	print_language: str | None = ...,
	now: int | bool = ...,
	raw_html: int | bool = ...,
	add_css: int | bool = ...,
	in_reply_to: str | None = ...,
	print_style: str | None = ...,
	print_settings: str | dict[str, object] | None = ...,
	**kwargs: object,
) -> dict[str, str]: ...
