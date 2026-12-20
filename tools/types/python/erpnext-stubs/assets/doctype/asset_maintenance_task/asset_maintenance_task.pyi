# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/assets/doctype/asset_maintenance_task/asset_maintenance_task.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class AssetMaintenanceTask(Document):
	assign_to: DF.Link | None
	assign_to_name: DF.ReadOnly | None
	certificate_required: DF.Check
	description: DF.TextEditor | None
	end_date: DF.Date | None
	last_completion_date: DF.Date | None
	maintenance_status: DF.Literal['Planned', 'Overdue', 'Cancelled']
	maintenance_task: DF.Data
	maintenance_type: DF.Literal['Preventive Maintenance', 'Calibration']
	next_due_date: DF.Date | None
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	periodicity: DF.Literal['', 'Daily', 'Weekly', 'Monthly', 'Quarterly', 'Half-yearly', 'Yearly', '2 Yearly', '3 Yearly']
	start_date: DF.Date
