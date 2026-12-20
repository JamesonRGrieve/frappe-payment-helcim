# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/core/doctype/user_permission/user_permission.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class UserPermission(Document):
	allow: DF.Link
	applicable_for: DF.Link | None
	apply_to_all_doctypes: DF.Check
	for_value: DF.DynamicLink
	hide_descendants: DF.Check
	is_default: DF.Check
	user: DF.Link
	def validate(self) -> None: ...
