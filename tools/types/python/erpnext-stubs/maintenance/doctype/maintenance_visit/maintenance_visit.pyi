# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/maintenance/doctype/maintenance_visit/maintenance_visit.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.maintenance.doctype.maintenance_visit_purpose.maintenance_visit_purpose import MaintenanceVisitPurpose
from erpnext.utilities.transaction_base import TransactionBase
from frappe.types import DF
class MaintenanceVisit(TransactionBase):
	address_display: DF.TextEditor | None
	amended_from: DF.Link | None
	company: DF.Link
	completion_status: DF.Literal['', 'Partially Completed', 'Fully Completed']
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.Data | None
	contact_person: DF.Link | None
	customer: DF.Link
	customer_address: DF.Link | None
	customer_feedback: DF.SmallText | None
	customer_group: DF.Link | None
	customer_name: DF.Data | None
	maintenance_schedule: DF.Link | None
	maintenance_schedule_detail: DF.Link | None
	maintenance_type: DF.Literal['', 'Scheduled', 'Unscheduled', 'Breakdown']
	mntc_date: DF.Date
	mntc_time: DF.Time | None
	naming_series: DF.Data
	purposes: DF.Table[MaintenanceVisitPurpose]
	status: DF.Literal['', 'Draft', 'Cancelled', 'Submitted']
	territory: DF.Link | None
	def validate(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
