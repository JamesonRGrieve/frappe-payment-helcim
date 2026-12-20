# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/contract_template/contract_template.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.crm.doctype.contract_template_fulfilment_terms.contract_template_fulfilment_terms import ContractTemplateFulfilmentTerms
from frappe.model.document import Document
from frappe.types import DF
class ContractTemplate(Document):
	contract_terms: DF.TextEditor | None
	fulfilment_terms: DF.Table[ContractTemplateFulfilmentTerms]
	requires_fulfilment: DF.Check
	title: DF.Data | None
	def validate(self) -> None: ...
