# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_payment_method/pos_payment_method.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class POSPaymentMethod(Document):
	default: DF.Check | None
	mode_of_payment: DF.Link
	allow_in_returns: DF.Check | None
