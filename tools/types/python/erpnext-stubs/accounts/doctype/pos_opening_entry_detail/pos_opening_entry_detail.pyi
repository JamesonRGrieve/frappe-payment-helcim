# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_opening_entry_detail/pos_opening_entry_detail.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class POSOpeningEntryDetail(Document):
	mode_of_payment: DF.Link
	opening_amount: DF.Currency
