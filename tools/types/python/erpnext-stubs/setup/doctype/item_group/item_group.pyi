# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/setup/doctype/item_group/item_group.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.stock.doctype.item_default.item_default import ItemDefault
from erpnext.stock.doctype.item_tax.item_tax import ItemTax
from frappe.types import DF
from frappe.utils.nestedset import NestedSet
class ItemGroup(NestedSet):
	image: DF.AttachImage | None
	is_group: DF.Check
	item_group_defaults: DF.Table[ItemDefault]
	item_group_name: DF.Data
	lft: DF.Int
	old_parent: DF.Link | None
	parent_item_group: DF.Link | None
	rgt: DF.Int
	taxes: DF.Table[ItemTax]
	def validate(self) -> None: ...
