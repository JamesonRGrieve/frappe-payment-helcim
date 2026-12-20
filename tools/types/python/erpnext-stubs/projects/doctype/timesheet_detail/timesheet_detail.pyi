# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/projects/doctype/timesheet_detail/timesheet_detail.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class TimesheetDetail(Document):
	activity_type: DF.Link | None
	base_billing_amount: DF.Currency
	base_billing_rate: DF.Currency
	base_costing_amount: DF.Currency
	base_costing_rate: DF.Currency
	billing_amount: DF.Currency
	billing_hours: DF.Float
	billing_rate: DF.Currency
	completed: DF.Check
	costing_amount: DF.Currency
	costing_rate: DF.Currency
	description: DF.SmallText | None
	expected_hours: DF.Float
	from_time: DF.Datetime | None
	hours: DF.Float
	is_billable: DF.Check
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	project: DF.Link | None
	project_name: DF.Data | None
	sales_invoice: DF.Link | None
	task: DF.Link | None
	to_time: DF.Datetime | None
