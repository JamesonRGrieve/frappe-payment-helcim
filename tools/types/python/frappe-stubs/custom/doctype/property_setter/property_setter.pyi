# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/custom/doctype/property_setter/property_setter.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class PropertySetter(Document):
	default_value: DF.Data | None
	doc_type: DF.Link
	doctype_or_field: DF.Literal['', 'DocField', 'DocType', 'DocType Link', 'DocType Action', 'DocType State']
	field_name: DF.Data | None
	is_system_generated: DF.Check
	module: DF.Link | None
	property: DF.Data
	property_type: DF.Data | None
	row_name: DF.Data | None
	value: DF.SmallText | None
	def validate(self) -> None: ...

# property_setter.py:74. Inserts a Property Setter (ignoring permissions) and returns it; value is stored as text.
def make_property_setter(
	doctype: str,
	fieldname: str | None,
	property: str,
	value: str | int | float | None,
	property_type: str | None,
	for_doctype: bool = ...,
	validate_fields_for_doctype: bool = ...,
	is_system_generated: bool = ...,
) -> PropertySetter: ...

# property_setter.py:103. Deletes the matching Property Setters; returns nothing.
def delete_property_setter(doc_type: str, property: str | None = ..., field_name: str | None = ..., row_name: str | None = ...) -> None: ...
