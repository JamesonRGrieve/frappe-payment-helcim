# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/accounts/party.py (erpnext v16.62.0, GPL-3.0) by its AST, then edited by hand.
# Hand-typed: get_party_account.
from collections.abc import Generator as _Generator
from typing import Literal, overload
from contextlib import contextmanager

from frappe.model.document import Document
from frappe import _dict
import datetime
import frappe
from frappe import _, msgprint, qb, scrub
from frappe.contacts.doctype.address.address import get_company_address, get_default_address
from frappe.core.doctype.user_permission.user_permission import get_user_permissions
from frappe.model.utils import get_fetch_values
from frappe.permissions import get_allowed_docs_for_doctype
from frappe.query_builder.functions import Abs, Date, Sum
from frappe.utils import add_days, add_months, cint, cstr, date_diff, flt, formatdate, get_last_day, getdate, nowdate
import erpnext
from erpnext import get_company_currency
from erpnext.accounts.utils import get_fiscal_year
from erpnext.exceptions import InvalidAccountCurrency, PartyDisabled, PartyFrozen
from erpnext.stock.doctype.price_list.price_list import is_price_list_enabled
from erpnext.utilities.regional import temporary_flag
from frappe.contacts.doctype.address.address import render_address as _render_address
PURCHASE_TRANSACTION_TYPES: set[str]
SALES_TRANSACTION_TYPES: set[str]
TRANSACTION_TYPES: set[str]
CROSS_PARTY_FIELD_NO_MAP: list[str]
class DuplicatePartyAccountError(frappe.ValidationError):
	...
def get_party_details(party: str | None = ..., account: str | None = ..., party_type: str = ..., company: str | None = ..., posting_date: str | datetime.date | None = ..., bill_date: str | datetime.date | None = ..., price_list: str | None = ..., currency: str | None = ..., doctype: str | None = ..., ignore_permissions: bool = ..., fetch_payment_terms_template: bool = ..., party_address: str | None = ..., company_address: str | None = ..., shipping_address: str | None = ..., dispatch_address: str | None = ..., pos_profile: str | None = ...) -> _dict[str, object]: ...
def get_default_price_list(party: Document) -> str | None: ...
def set_price_list(party_details: _dict[str, object], party: Document, party_type: str, given_price_list: str | None, pos: str | None = ..., doctype: str | None = ...) -> None: ...
# party.py:476: the party's receivable/payable account (the company default when the party has none); with
# include_advance=True, a list of it and the advance account when one is set.
@overload
def get_party_account(
	party_type: str, party: str | None = ..., company: str | None = ..., include_advance: Literal[False] = ...
) -> str | None: ...
@overload
def get_party_account(
	party_type: str, party: str | None = ..., company: str | None = ..., *, include_advance: Literal[True]
) -> list[str | None]: ...
def get_party_gle_currency(party_type: str, party: str, company: str) -> str | None: ...
def validate_party_accounts(doc: Document) -> None: ...
def set_taxes(party: str | None, party_type: str, posting_date: str | datetime.date | None, company: str, customer_group: str | None = ..., supplier_group: str | None = ..., tax_category: str | None = ..., billing_address: str | None = ..., shipping_address: str | None = ..., use_for_shopping_cart: bool | int | None = ...) -> str | None: ...
def get_dashboard_info(party_type: str, party: str, loyalty_program: str | None = ...) -> list[dict[str, object]] | None: ...
def get_party_shipping_address(doctype: str, name: str) -> str | None: ...
def get_default_contact(doctype: str, name: str) -> str | None: ...
