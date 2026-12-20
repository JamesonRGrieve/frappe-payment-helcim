# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/prospect_lead/prospect_lead.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class ProspectLead(Document):
	lead: DF.Link
	lead_name: DF.Data | None
	status: DF.Data | None
	email: DF.Data | None
	mobile_no: DF.Data | None
	lead_owner: DF.Data | None
