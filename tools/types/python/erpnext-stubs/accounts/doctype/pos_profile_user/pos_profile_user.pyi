# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_profile_user/pos_profile_user.py (erpnext v16, field types only from its doctype JSON).
from frappe.model.document import Document
from frappe.types import DF
class POSProfileUser(Document):
	default: DF.Check | None
	user: DF.Link | None
