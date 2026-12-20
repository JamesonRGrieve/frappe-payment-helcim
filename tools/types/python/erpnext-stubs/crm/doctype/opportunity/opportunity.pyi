# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/opportunity/opportunity.py (erpnext v16, field types only from its doctype JSON).
from erpnext.crm.utils import CRMNote
from erpnext.utilities.transaction_base import TransactionBase
from frappe.types import DF
class Opportunity(TransactionBase, CRMNote):
	naming_series: DF.Literal['CRM-OPP-.YYYY.-']
	opportunity_from: DF.Link
	party_name: DF.DynamicLink
	customer_name: DF.Data | None
	title: DF.Data | None
	opportunity_type: DF.Link | None
	status: DF.Literal['Open', 'Quotation', 'Converted', 'Lost', 'Replied', 'Closed']
	order_lost_reason: DF.SmallText | None
	lost_on: DF.Date | None
	expected_closing: DF.Date | None
	currency: DF.Link | None
	opportunity_amount: DF.Currency | None
	sales_stage: DF.Link | None
	probability: DF.Percent | None
	items: DF.Table[OpportunityItem]
	customer_address: DF.Link | None
	address_display: DF.TextEditor | None
	territory: DF.Link | None
	customer_group: DF.Link | None
	contact_person: DF.Link | None
	contact_display: DF.SmallText | None
	contact_email: DF.Data | None
	contact_mobile: DF.Data | None
	company: DF.Link
	transaction_date: DF.Date
	amended_from: DF.Link | None
	lost_reasons: DF.TableMultiSelect[OpportunityLostReasonDetail]
	first_response_time: DF.Duration | None
	language: DF.Link | None
	base_opportunity_amount: DF.Currency | None
	base_total: DF.Currency | None
	total: DF.Currency | None
	conversion_rate: DF.Float | None
	competitors: DF.TableMultiSelect[CompetitorDetail]
	no_of_employees: DF.Literal['1-10', '11-50', '51-200', '201-500', '501-1000', '1000+'] | None
	annual_revenue: DF.Currency | None
	industry: DF.Link | None
	market_segment: DF.Link | None
	opportunity_owner: DF.Link | None
	website: DF.Data | None
	whatsapp: DF.Data | None
	phone: DF.Data | None
	phone_ext: DF.Data | None
	job_title: DF.Data | None
	notes: DF.Table[CRMNoteRow]
	city: DF.Data | None
	state: DF.Data | None
	country: DF.Link | None
	utm_source: DF.Link | None
	utm_campaign: DF.Link | None
	utm_medium: DF.Link | None
	utm_content: DF.Data | None
