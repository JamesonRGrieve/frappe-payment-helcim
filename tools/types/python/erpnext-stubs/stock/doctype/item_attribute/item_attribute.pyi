# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/item_attribute/item_attribute.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.stock.doctype.item_attribute_value.item_attribute_value import ItemAttributeValue
from frappe.model.document import Document
from frappe.types import DF
import frappe
class ItemAttribute(Document):
	attribute_name: DF.Data
	disabled: DF.Check
	from_range: DF.Float
	increment: DF.Float
	item_attribute_values: DF.Table[ItemAttributeValue]
	numeric_values: DF.Check
	to_range: DF.Float
	def validate(self) -> None: ...
class ItemAttributeIncrementError(frappe.ValidationError):
	...
