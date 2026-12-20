# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/support/doctype/warranty_claim/warranty_claim.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.utilities.transaction_base import TransactionBase
from frappe.types import DF
class WarrantyClaim(TransactionBase):
	address_display: DF.TextEditor | None
	amc_expiry_date: DF.Date | None
	amended_from: DF.Link | None
	company: DF.Link
	complaint: DF.TextEditor
	complaint_date: DF.Date
	complaint_raised_by: DF.Data | None
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.Data | None
	contact_person: DF.Link | None
	customer: DF.Link
	customer_address: DF.Link | None
	customer_group: DF.Link | None
	customer_name: DF.Data | None
	description: DF.SmallText | None
	from_company: DF.Data | None
	item_code: DF.Link | None
	item_name: DF.Data | None
	naming_series: DF.Data
	resolution_date: DF.Datetime | None
	resolution_details: DF.Text | None
	resolved_by: DF.Link | None
	serial_no: DF.Link | None
	service_address: DF.SmallText | None
	status: DF.Literal['', 'Open', 'Closed', 'Work In Progress', 'Cancelled']
	territory: DF.Link | None
	warranty_amc_status: DF.Literal['', 'Under Warranty', 'Out of Warranty', 'Under AMC', 'Out of AMC']
	warranty_expiry_date: DF.Date | None
	def validate(self) -> None: ...
