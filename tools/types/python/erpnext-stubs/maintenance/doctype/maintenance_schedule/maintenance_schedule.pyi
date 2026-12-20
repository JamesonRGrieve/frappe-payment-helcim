# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/maintenance/doctype/maintenance_schedule/maintenance_schedule.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.maintenance.doctype.maintenance_visit.maintenance_visit import MaintenanceVisit
from erpnext.maintenance.doctype.maintenance_schedule_detail.maintenance_schedule_detail import MaintenanceScheduleDetail
from erpnext.maintenance.doctype.maintenance_schedule_item.maintenance_schedule_item import MaintenanceScheduleItem
from erpnext.utilities.transaction_base import TransactionBase
from frappe.model.document import Document
from frappe.types import DF
class MaintenanceSchedule(TransactionBase):
	address_display: DF.TextEditor | None
	amended_from: DF.Link | None
	company: DF.Link
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.Data | None
	contact_person: DF.Link | None
	customer: DF.Link | None
	customer_address: DF.Link | None
	customer_group: DF.Link | None
	customer_name: DF.Data | None
	items: DF.Table[MaintenanceScheduleItem]
	naming_series: DF.Data
	schedules: DF.Table[MaintenanceScheduleDetail]
	status: DF.Literal['', 'Draft', 'Submitted', 'Cancelled']
	territory: DF.Link | None
	transaction_date: DF.Date
	def on_submit(self) -> None: ...
	def validate(self) -> None: ...
	def on_cancel(self) -> None: ...

# L.542. The mapped Maintenance Visit (frappe.model.mapper.get_mapped_doc into target_doc, or a new one).
def make_maintenance_visit(source_name: str, target_doc: Document | str | None = ..., item_name: str | None = ..., s_id: str | None = ...) -> MaintenanceVisit: ...
