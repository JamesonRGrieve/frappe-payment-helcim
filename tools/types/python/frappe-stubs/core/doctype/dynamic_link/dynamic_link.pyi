# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/core/doctype/dynamic_link/dynamic_link.py (frappe v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class DynamicLink(Document):
	link_doctype: DF.Link
	link_name: DF.DynamicLink
	link_title: DF.ReadOnly | None
