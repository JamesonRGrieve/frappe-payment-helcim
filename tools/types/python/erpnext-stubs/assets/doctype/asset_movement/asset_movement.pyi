# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/assets/doctype/asset_movement/asset_movement.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.assets.doctype.asset_movement_item.asset_movement_item import AssetMovementItem
from frappe.model.document import Document
from frappe.types import DF
class AssetMovement(Document):
	amended_from: DF.Link | None
	assets: DF.Table[AssetMovementItem]
	company: DF.Link
	purpose: DF.Literal['', 'Issue', 'Receipt', 'Transfer', 'Transfer and Issue']
	reference_doctype: DF.Link | None
	reference_name: DF.DynamicLink | None
	transaction_date: DF.Datetime
	def validate(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
