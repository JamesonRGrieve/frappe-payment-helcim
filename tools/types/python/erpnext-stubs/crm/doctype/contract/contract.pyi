# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/crm/doctype/contract/contract.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.crm.doctype.contract_fulfilment_checklist.contract_fulfilment_checklist import ContractFulfilmentChecklist
from frappe.model.document import Document
from frappe.types import DF
class Contract(Document):
	amended_from: DF.Link | None
	contract_template: DF.Link | None
	contract_terms: DF.TextEditor
	document_name: DF.DynamicLink | None
	document_type: DF.Literal['', 'Quotation', 'Project', 'Sales Order', 'Purchase Order', 'Sales Invoice', 'Purchase Invoice']
	end_date: DF.Date | None
	fulfilment_deadline: DF.Date | None
	fulfilment_status: DF.Literal['N/A', 'Unfulfilled', 'Partially Fulfilled', 'Fulfilled', 'Lapsed']
	fulfilment_terms: DF.Table[ContractFulfilmentChecklist]
	ip_address: DF.Data | None
	is_signed: DF.Check
	party_full_name: DF.Data | None
	party_name: DF.DynamicLink
	party_type: DF.Literal['Customer', 'Supplier', 'Employee']
	party_user: DF.Link | None
	requires_fulfilment: DF.Check
	signed_by_company: DF.Link | None
	signed_on: DF.Datetime | None
	signee: DF.Data | None
	start_date: DF.Date | None
	status: DF.Literal['Unsigned', 'Active', 'Inactive', 'Cancelled']
	def validate(self) -> None: ...
	def set_missing_values(self) -> None: ...
	def before_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
