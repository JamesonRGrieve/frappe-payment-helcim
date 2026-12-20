# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/competitor_detail/competitor_detail.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class CompetitorDetail(Document):
	competitor: DF.Link
