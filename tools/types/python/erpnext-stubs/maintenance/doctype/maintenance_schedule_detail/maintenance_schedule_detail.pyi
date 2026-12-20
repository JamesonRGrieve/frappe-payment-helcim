# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/maintenance/doctype/maintenance_schedule_detail/maintenance_schedule_detail.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class MaintenanceScheduleDetail(Document):
	actual_date: DF.Date | None
	completion_status: DF.Literal['Pending', 'Partially Completed', 'Fully Completed']
	item_code: DF.Link | None
	item_name: DF.Data | None
	item_reference: DF.Link | None
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	sales_person: DF.Link | None
	scheduled_date: DF.Date
	serial_no: DF.SmallText | None
