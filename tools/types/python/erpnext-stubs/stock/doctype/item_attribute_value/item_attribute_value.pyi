# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/item_attribute_value/item_attribute_value.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class ItemAttributeValue(Document):
	abbr: DF.Data
	attribute_value: DF.Data
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
