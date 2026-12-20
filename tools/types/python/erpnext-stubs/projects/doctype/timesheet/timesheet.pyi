# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/projects/doctype/timesheet/timesheet.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.projects.doctype.timesheet_detail.timesheet_detail import TimesheetDetail
from frappe.model.document import Document
from frappe.types import DF
import frappe
class OverlapError(frappe.ValidationError):
	...
class Timesheet(Document):
	amended_from: DF.Link | None
	base_total_billable_amount: DF.Currency
	base_total_billed_amount: DF.Currency
	base_total_costing_amount: DF.Currency
	company: DF.Link | None
	currency: DF.Link | None
	customer: DF.Link | None
	department: DF.Link | None
	employee: DF.Link | None
	employee_name: DF.Data | None
	end_date: DF.Date | None
	exchange_rate: DF.Float
	naming_series: DF.Data
	note: DF.TextEditor | None
	parent_project: DF.Link | None
	per_billed: DF.Percent
	sales_invoice: DF.Link | None
	start_date: DF.Date | None
	status: DF.Literal['Draft', 'Submitted', 'Partially Billed', 'Billed', 'Payslip', 'Completed', 'Cancelled']
	time_logs: DF.Table[TimesheetDetail]
	title: DF.Data | None
	total_billable_amount: DF.Currency
	total_billable_hours: DF.Float
	total_billed_amount: DF.Currency
	total_billed_hours: DF.Float
	total_costing_amount: DF.Currency
	total_hours: DF.Float
	user: DF.Link | None
	def validate(self) -> None: ...
	def on_update_after_submit(self) -> None: ...
	def set_status(self) -> None: ...
	def set_user(self) -> None: ...
	def on_cancel(self) -> None: ...
	def before_submit(self) -> None: ...
	def on_submit(self) -> None: ...
