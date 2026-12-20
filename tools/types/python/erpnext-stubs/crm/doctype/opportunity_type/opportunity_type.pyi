# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/opportunity_type/opportunity_type.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class OpportunityType(Document):
	description: DF.SmallText | None
