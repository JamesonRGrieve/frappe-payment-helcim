# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/bank_account/bank_account.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class BankAccount(Document):
	account: DF.Link | None
	account_name: DF.Data
	account_subtype: DF.Link | None
	account_type: DF.Link | None
	bank: DF.Link
	bank_account_no: DF.Data | None
	branch_code: DF.Data | None
	company: DF.Link | None
	disabled: DF.Check
	iban: DF.Data | None
	integration_id: DF.Data | None
	is_company_account: DF.Check
	is_credit_card: DF.Check
	is_default: DF.Check
	last_integration_date: DF.Date | None
	mask: DF.Data | None
	party: DF.DynamicLink | None
	party_type: DF.Link | None
	statement_password: DF.Password | None
	def validate(self) -> None: ...
