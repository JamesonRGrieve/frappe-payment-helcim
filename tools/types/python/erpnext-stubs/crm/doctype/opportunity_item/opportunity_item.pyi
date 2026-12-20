# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/opportunity_item/opportunity_item.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class OpportunityItem(Document):
	item_code: DF.Link | None
	qty: DF.Float | None
	item_group: DF.Link | None
	brand: DF.Link | None
	uom: DF.Link | None
	item_name: DF.Data | None
	description: DF.TextEditor | None
	image: DF.Attach | None
	image_view: DF.Image | None
	rate: DF.Currency
	base_amount: DF.Currency
	amount: DF.Currency
	base_rate: DF.Currency
