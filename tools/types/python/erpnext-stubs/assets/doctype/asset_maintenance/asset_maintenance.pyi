# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/assets/doctype/asset_maintenance/asset_maintenance.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.assets.doctype.asset_maintenance_task.asset_maintenance_task import AssetMaintenanceTask
from frappe.model.document import Document
from frappe.types import DF
class AssetMaintenance(Document):
	asset_category: DF.Link | None
	asset_maintenance_tasks: DF.Table[AssetMaintenanceTask]
	asset_name: DF.Link
	company: DF.Link
	item_code: DF.ReadOnly | None
	item_name: DF.ReadOnly | None
	maintenance_manager: DF.Data | None
	maintenance_manager_name: DF.ReadOnly | None
	maintenance_team: DF.Link
	def validate(self) -> None: ...
