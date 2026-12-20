# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/contacts/doctype/address/address.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.core.doctype.dynamic_link.dynamic_link import DynamicLink
from frappe.model.document import Document
from frappe.types import DF
def get_address_display(address_dict: dict[str, object] | str | None) -> str | None: ...
def get_default_address(doctype: str, name: str | None, sort_key: str = ...) -> str | None: ...
class Address(Document):
	address_line1: DF.Data
	address_line2: DF.Data | None
	address_title: DF.Data | None
	address_type: DF.Literal['Billing', 'Shipping', 'Office', 'Personal', 'Plant', 'Postal', 'Shop', 'Subsidiary', 'Warehouse', 'Current', 'Permanent', 'Other']
	city: DF.Data
	country: DF.Link
	county: DF.Data | None
	disabled: DF.Check
	email_id: DF.Data | None
	fax: DF.Data | None
	is_primary_address: DF.Check
	is_shipping_address: DF.Check
	links: DF.Table[DynamicLink]
	phone: DF.Data | None
	pincode: DF.Data | None
	state: DF.Data | None
	def validate(self) -> None: ...
