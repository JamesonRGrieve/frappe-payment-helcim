# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/prospect_opportunity/prospect_opportunity.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class ProspectOpportunity(Document):
	opportunity: DF.Link | None
	amount: DF.Currency | None
	stage: DF.Data | None
	probability: DF.Percent | None
	expected_closing: DF.Date | None
	currency: DF.Link | None
	deal_owner: DF.Data | None
	contact_person: DF.Link | None
