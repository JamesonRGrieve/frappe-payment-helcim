# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/contacts/doctype/contact/contact.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.contacts.doctype.contact_email.contact_email import ContactEmail
from frappe.contacts.doctype.contact_phone.contact_phone import ContactPhone
from frappe.core.doctype.dynamic_link.dynamic_link import DynamicLink
from frappe.model.document import Document
from frappe.types import DF
def get_default_contact(doctype: str, name: str) -> str | None: ...
class Contact(Document):
	address: DF.Link | None
	company_name: DF.Data | None
	department: DF.Data | None
	designation: DF.Data | None
	email_id: DF.Data | None
	email_ids: DF.Table[ContactEmail]
	first_name: DF.Data | None
	full_name: DF.Data | None
	gender: DF.Link | None
	google_contacts: DF.Link | None
	google_contacts_id: DF.Data | None
	image: DF.AttachImage | None
	is_primary_contact: DF.Check
	last_name: DF.Data | None
	links: DF.Table[DynamicLink]
	middle_name: DF.Data | None
	mobile_no: DF.Data | None
	phone: DF.Data | None
	phone_nos: DF.Table[ContactPhone]
	pulled_from_google_contacts: DF.Check
	salutation: DF.Link | None
	status: DF.Literal['Passive', 'Open', 'Replied']
	sync_with_google_contacts: DF.Check
	unsubscribed: DF.Check
	user: DF.Link | None
	def validate(self) -> None: ...
	def set_user(self) -> None: ...
	def add_email(self, email_id: str, is_primary: bool | int = ..., autosave: bool = ...) -> None: ...
	def add_phone(self, phone: str, is_primary_phone: bool | int = ..., is_primary_mobile_no: bool | int = ..., autosave: bool = ...) -> None: ...
