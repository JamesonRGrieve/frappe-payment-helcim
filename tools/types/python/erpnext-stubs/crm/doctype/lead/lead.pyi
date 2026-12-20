# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/lead/lead.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.controllers.selling_controller import SellingController
from erpnext.crm.utils import CRMNote
from frappe.types import DF
class Lead(SellingController, CRMNote):
	annual_revenue: DF.Currency
	blog_subscriber: DF.Check
	city: DF.Data | None
	company: DF.Link | None
	company_name: DF.Data | None
	country: DF.Link | None
	customer: DF.Link | None
	disabled: DF.Check
	email_id: DF.Data | None
	fax: DF.Data | None
	first_name: DF.Data | None
	gender: DF.Link | None
	image: DF.AttachImage | None
	industry: DF.Link | None
	job_title: DF.Data | None
	language: DF.Link | None
	last_name: DF.Data | None
	lead_name: DF.Data | None
	lead_owner: DF.Link | None
	market_segment: DF.Link | None
	middle_name: DF.Data | None
	mobile_no: DF.Data | None
	naming_series: DF.Data
	no_of_employees: DF.Literal['1-10', '11-50', '51-200', '201-500', '501-1000', '1000+']
	notes: DF.Table[CRMNote]
	phone: DF.Data | None
	phone_ext: DF.Data | None
	qualification_status: DF.Literal['Unqualified', 'In Process', 'Qualified']
	qualified_by: DF.Link | None
	qualified_on: DF.Date | None
	request_type: DF.Literal['', 'Product Enquiry', 'Request for Information', 'Suggestions', 'Other']
	salutation: DF.Link | None
	state: DF.Data | None
	status: DF.Literal['Lead', 'Open', 'Replied', 'Opportunity', 'Quotation', 'Lost Quotation', 'Interested', 'Converted', 'Do Not Contact']
	territory: DF.Link | None
	title: DF.Data | None
	type: DF.Literal['', 'Client', 'Channel Partner', 'Consultant']
	unsubscribed: DF.Check
	utm_campaign: DF.Link | None
	utm_content: DF.Data | None
	utm_medium: DF.Link | None
	utm_source: DF.Link | None
	website: DF.Data | None
	whatsapp_no: DF.Data | None
	def validate(self) -> None: ...
	def set_status(self, update: bool = ..., status: str | None = ..., update_modified: bool = ...) -> None: ...
	def set_title(self) -> None: ...
