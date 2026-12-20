from frappe.model.document import Document
# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/accounts/doctype/payment_entry/payment_entry.py (erpnext v16.62.0, GPL-3.0) by
# its AST, then edited by hand. Hand-typed: get_payment_entry.
from collections.abc import Generator as _Generator
from contextlib import contextmanager

import datetime
from frappe import _dict
# The child-table controllers its DF.Table fields name (the source imports them under TYPE_CHECKING).
from erpnext.accounts.doctype.advance_taxes_and_charges.advance_taxes_and_charges import AdvanceTaxesandCharges
from erpnext.accounts.doctype.payment_entry_deduction.payment_entry_deduction import PaymentEntryDeduction
from erpnext.accounts.doctype.payment_entry_reference.payment_entry_reference import PaymentEntryReference
from erpnext.accounts.doctype.tax_withholding_entry.tax_withholding_entry import TaxWithholdingEntry
import json
from datetime import date
from functools import reduce
import frappe
from frappe import ValidationError, _, qb, scrub, throw
from frappe.model.meta import get_field_precision
from frappe.query_builder import Tuple
from frappe.query_builder.functions import Count
from frappe.utils import cint, comma_or, flt, getdate, nowdate
from frappe.utils.data import comma_and, fmt_money, get_link_to_form
from frappe.types import DF
from pypika import Case
from pypika.functions import Coalesce, Sum
import erpnext
from erpnext.accounts.doctype.accounting_dimension.accounting_dimension import get_dimensions
from erpnext.accounts.doctype.bank_account.bank_account import get_bank_account_details, get_default_company_bank_account, get_party_bank_account
from erpnext.accounts.doctype.invoice_discounting.invoice_discounting import get_party_account_based_on_invoice_discounting
from erpnext.accounts.doctype.journal_entry.journal_entry import get_default_bank_cash_account
from erpnext.accounts.doctype.mode_of_payment.mode_of_payment import validate_enabled_mode_of_payment
from erpnext.accounts.doctype.repost_accounting_ledger.repost_accounting_ledger import validate_docs_for_deferred_accounting, validate_docs_for_voucher_types
from erpnext.accounts.doctype.tax_withholding_entry.tax_withholding_entry import PaymentTaxWithholding
from erpnext.accounts.general_ledger import make_gl_entries, make_reverse_gl_entries, make_round_off_gle, process_gl_map
from erpnext.accounts.party import complete_contact_details, get_default_contact, get_party_account, validate_party_company
from erpnext.accounts.utils import cancel_exchange_gain_loss_journal, get_account_currency, get_advance_payment_doctypes, get_outstanding_invoices, get_reconciliation_effect_date, sync_payment_schedule_outstanding
from erpnext.controllers.accounts_controller import AccountsController, validate_taxes_and_charges
from erpnext.controllers.queries import has_ignored_field
from erpnext.setup.utils import get_exchange_rate
class InvalidPaymentEntry(ValidationError):
	...
class PaymentEntry(AccountsController):
	amended_from: DF.Link | None
	apply_tds: DF.Check
	auto_repeat: DF.Link | None
	bank: DF.ReadOnly | None
	bank_account: DF.Link | None
	bank_account_no: DF.ReadOnly | None
	base_in_words: DF.SmallText | None
	base_paid_amount: DF.Currency
	base_paid_amount_after_tax: DF.Currency
	base_received_amount: DF.Currency
	base_received_amount_after_tax: DF.Currency
	base_total_allocated_amount: DF.Currency
	base_total_taxes_and_charges: DF.Currency
	book_advance_payments_in_separate_party_account: DF.Check
	clearance_date: DF.Date | None
	company: DF.Link
	contact_email: DF.Data | None
	contact_person: DF.Link | None
	cost_center: DF.Link | None
	custom_remarks: DF.Check
	deductions: DF.Table[PaymentEntryDeduction]
	difference_amount: DF.Currency
	ignore_tax_withholding_threshold: DF.Check
	in_words: DF.SmallText | None
	is_opening: DF.Literal['No', 'Yes']
	letter_head: DF.Link | None
	mode_of_payment: DF.Link | None
	naming_series: DF.Data
	override_tax_withholding_entries: DF.Check
	paid_amount: DF.Currency
	paid_amount_after_tax: DF.Currency
	paid_from: DF.Link
	paid_from_account_currency: DF.Link
	paid_from_account_type: DF.Data | None
	paid_to: DF.Link
	paid_to_account_currency: DF.Link
	paid_to_account_type: DF.Data | None
	party: DF.DynamicLink | None
	party_bank_account: DF.Link | None
	party_name: DF.Data | None
	party_type: DF.Link | None
	payment_order: DF.Link | None
	payment_order_status: DF.Literal['Initiated', 'Payment Ordered']
	payment_term_discounts_calculated: DF.Check
	payment_type: DF.Literal['Receive', 'Pay', 'Internal Transfer']
	posting_date: DF.Date
	print_heading: DF.Link | None
	project: DF.Link | None
	purchase_taxes_and_charges_template: DF.Link | None
	received_amount: DF.Currency
	received_amount_after_tax: DF.Currency
	reconcile_on_advance_payment_date: DF.Check
	reference_date: DF.Date | None
	reference_no: DF.Data | None
	references: DF.Table[PaymentEntryReference]
	remarks: DF.SmallText | None
	sales_taxes_and_charges_template: DF.Link | None
	source_exchange_rate: DF.Float
	status: DF.Literal['', 'Draft', 'Submitted', 'Cancelled']
	target_exchange_rate: DF.Float
	tax_withholding_category: DF.Link | None
	tax_withholding_entries: DF.Table[TaxWithholdingEntry]
	tax_withholding_group: DF.Link | None
	taxes: DF.Table[AdvanceTaxesandCharges]
	title: DF.Data | None
	total_allocated_amount: DF.Currency
	total_taxes_and_charges: DF.Currency
	unallocated_amount: DF.Currency
	def __init__(self, *args: object, **kwargs: object) -> None: ...
	def setup_party_account_field(self) -> None: ...
	def validate(self) -> None: ...
	def before_save(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_update_after_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
	def term_based_allocation_enabled_for_reference(self, reference_doctype: str, reference_name: str) -> bool: ...
	def set_missing_values(self) -> None: ...
	def set_missing_ref_details(self, force: bool = ..., update_ref_details_only_for: list | None = ..., reference_exchange_details: dict | None = ...) -> None: ...
	def set_status(self) -> None: ...
	def set_amounts(self) -> None: ...
	def set_title(self) -> None: ...
	def get_exchange_rate(self) -> float: ...
	party_account_field: str | None
	party_account: str | None
	party_account_currency: str | None
	ignore_linked_doctypes: tuple[str, ...]
	transaction_currency: str
	transaction_exchange_rate: float
def get_currency_data(outstanding_refdocs: list, company: str | None = ...) -> dict: ...
def get_split_invoice_rows(invoice: dict, payment_term_template: str, exc_rates: dict) -> list: ...
def get_party_details(company: str, party_type: str, party: str, date: str | datetime.date | None, cost_center: str | None = ...) -> dict[str, object]: ...
# payment_entry.py:3159: an unsaved Payment Entry against the dt/dn document.
def get_payment_entry(
	dt: str,
	dn: str,
	party_amount: int | float | None = ...,
	bank_account: str | None = ...,
	bank_amount: int | float | None = ...,
	party_type: str | None = ...,
	payment_type: str | None = ...,
	reference_date: str | date | None = ...,
	created_from_payment_request: bool | None = ...,
) -> PaymentEntry: ...
def get_bank_cash_account(doc: Document, bank_account: str | None) -> _dict[str, object]: ...
def get_linked_bank_transactions(payment_entry: str) -> list: ...
