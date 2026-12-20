# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/setup/doctype/terms_and_conditions/terms_and_conditions.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class TermsandConditions(Document):
	buying: DF.Check
	copy_attachments_to_transaction: DF.Check
	disabled: DF.Check
	selling: DF.Check
	terms: DF.TextEditor | None
	title: DF.Data
	def validate(self) -> None: ...
