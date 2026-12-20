# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/selling/doctype/customer/customer.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.allowed_to_transact_with.allowed_to_transact_with import AllowedToTransactWith
from erpnext.accounts.doctype.party_account.party_account import PartyAccount
from erpnext.selling.doctype.customer_credit_limit.customer_credit_limit import CustomerCreditLimit
from erpnext.selling.doctype.sales_team.sales_team import SalesTeam
from erpnext.selling.doctype.supplier_number_at_customer.supplier_number_at_customer import SupplierNumberAtCustomer
from erpnext.stock.doctype.company_restriction.company_restriction import CompanyRestriction
from erpnext.utilities.doctype.portal_user.portal_user import PortalUser
from erpnext.utilities.transaction_base import TransactionBase
from frappe.types import DF
class Customer(TransactionBase):
	account_manager: DF.Link | None
	accounts: DF.Table[PartyAccount]
	alias: DF.Data | None
	allowed_companies: DF.TableMultiSelect[CompanyRestriction]
	companies: DF.Table[AllowedToTransactWith]
	credit_limits: DF.Table[CustomerCreditLimit]
	customer_details: DF.Text | None
	customer_group: DF.Link | None
	customer_name: DF.Data
	customer_pos_id: DF.Data | None
	customer_primary_address: DF.Link | None
	customer_primary_contact: DF.Link | None
	customer_type: DF.Literal['Company', 'Individual', 'Partnership']
	default_bank_account: DF.Link | None
	default_commission_rate: DF.Float
	default_currency: DF.Link | None
	default_price_list: DF.Link | None
	default_sales_partner: DF.Link | None
	disabled: DF.Check
	dn_required: DF.Check
	email_id: DF.ReadOnly | None
	first_name: DF.ReadOnly | None
	gender: DF.Link | None
	image: DF.AttachImage | None
	industry: DF.Link | None
	is_frozen: DF.Check
	is_internal_customer: DF.Check
	language: DF.Link | None
	last_name: DF.ReadOnly | None
	lead_name: DF.Link | None
	loyalty_program: DF.Link | None
	loyalty_program_tier: DF.Data | None
	market_segment: DF.Link | None
	mobile_no: DF.ReadOnly | None
	naming_series: DF.Data
	on_hold: DF.Check
	opportunity_name: DF.Link | None
	payment_terms: DF.Link | None
	portal_users: DF.Table[PortalUser]
	primary_address: DF.TextEditor | None
	prospect_name: DF.Link | None
	release_date: DF.Date | None
	represents_company: DF.Link | None
	restrict_to_companies: DF.Check
	sales_team: DF.Table[SalesTeam]
	so_required: DF.Check
	supplier_numbers: DF.Table[SupplierNumberAtCustomer]
	tax_category: DF.Link | None
	tax_id: DF.Data | None
	tax_withholding_category: DF.Link | None
	tax_withholding_group: DF.Link | None
	territory: DF.Link | None
	website: DF.Data | None
	def validate(self) -> None: ...
