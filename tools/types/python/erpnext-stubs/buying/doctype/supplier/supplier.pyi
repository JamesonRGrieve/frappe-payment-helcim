# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/buying/doctype/supplier/supplier.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.allowed_to_transact_with.allowed_to_transact_with import AllowedToTransactWith
from erpnext.accounts.doctype.party_account.party_account import PartyAccount
from erpnext.buying.doctype.customer_number_at_supplier.customer_number_at_supplier import CustomerNumberAtSupplier
from erpnext.stock.doctype.company_restriction.company_restriction import CompanyRestriction
from erpnext.utilities.doctype.portal_user.portal_user import PortalUser
from erpnext.utilities.transaction_base import TransactionBase
from frappe.types import DF
class Supplier(TransactionBase):
	accounts: DF.Table[PartyAccount]
	alias: DF.Data | None
	allow_purchase_invoice_creation_without_purchase_order: DF.Check
	allow_purchase_invoice_creation_without_purchase_receipt: DF.Check
	allowed_companies: DF.TableMultiSelect[CompanyRestriction]
	companies: DF.Table[AllowedToTransactWith]
	country: DF.Link | None
	customer_numbers: DF.Table[CustomerNumberAtSupplier]
	default_bank_account: DF.Link | None
	default_currency: DF.Link | None
	default_price_list: DF.Link | None
	disabled: DF.Check
	email_id: DF.ReadOnly | None
	gender: DF.Link | None
	hold_type: DF.Literal['All', 'Invoices', 'Payments']
	image: DF.AttachImage | None
	is_frozen: DF.Check
	is_internal_supplier: DF.Check
	is_transporter: DF.Check
	language: DF.Link | None
	mobile_no: DF.ReadOnly | None
	naming_series: DF.Data
	on_hold: DF.Check
	payment_terms: DF.Link | None
	portal_users: DF.Table[PortalUser]
	prevent_pos: DF.Check
	prevent_rfqs: DF.Check
	primary_address: DF.TextEditor | None
	release_date: DF.Date | None
	represents_company: DF.Link | None
	restrict_to_companies: DF.Check
	supplier_details: DF.Text | None
	supplier_group: DF.Link | None
	supplier_name: DF.Data
	supplier_primary_address: DF.Link | None
	supplier_primary_contact: DF.Link | None
	supplier_type: DF.Literal['Company', 'Individual', 'Partnership']
	tax_category: DF.Link | None
	tax_id: DF.Data | None
	tax_withholding_category: DF.Link | None
	tax_withholding_group: DF.Link | None
	warn_pos: DF.Check
	warn_rfqs: DF.Check
	website: DF.Data | None
	def validate(self) -> None: ...
