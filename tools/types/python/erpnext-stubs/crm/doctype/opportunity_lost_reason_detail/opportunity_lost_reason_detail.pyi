# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/opportunity_lost_reason_detail/opportunity_lost_reason_detail.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class OpportunityLostReasonDetail(Document):
	lost_reason: DF.Link | None
