# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/prospect/prospect.py (erpnext v16, field types only from its doctype JSON).
from erpnext.crm.doctype.crm_note.crm_note import CRMNote as CRMNoteRow
from erpnext.crm.doctype.prospect_lead.prospect_lead import ProspectLead
from erpnext.crm.doctype.prospect_opportunity.prospect_opportunity import ProspectOpportunity
from erpnext.crm.utils import CRMNote
from frappe.types import DF
class Prospect(CRMNote):
	company_name: DF.Data | None
	industry: DF.Link | None
	market_segment: DF.Link | None
	customer_group: DF.Link | None
	territory: DF.Link | None
	no_of_employees: DF.Literal['1-10', '11-50', '51-200', '201-500', '501-1000', '1000+'] | None
	annual_revenue: DF.Currency | None
	fax: DF.Data | None
	website: DF.Data | None
	prospect_owner: DF.Link | None
	company: DF.Link
	opportunities: DF.Table[ProspectOpportunity]
	leads: DF.Table[ProspectLead]
	notes: DF.Table[CRMNoteRow]
