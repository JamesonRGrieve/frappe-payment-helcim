# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/assets/doctype/asset_maintenance_log/asset_maintenance_log.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class AssetMaintenanceLog(Document):
	actions_performed: DF.TextEditor | None
	amended_from: DF.Link | None
	asset_maintenance: DF.Link | None
	asset_name: DF.ReadOnly | None
	assign_to_name: DF.ReadOnly | None
	certificate_attachement: DF.Attach | None
	completion_date: DF.Date | None
	description: DF.ReadOnly | None
	due_date: DF.Date | None
	has_certificate: DF.Check
	item_code: DF.ReadOnly | None
	item_name: DF.ReadOnly | None
	maintenance_status: DF.Literal['Planned', 'Completed', 'Cancelled', 'Overdue']
	maintenance_type: DF.ReadOnly | None
	naming_series: DF.Data
	periodicity: DF.Data | None
	task: DF.Link | None
	task_assignee_email: DF.Data | None
	task_name: DF.Data | None
	def validate(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
