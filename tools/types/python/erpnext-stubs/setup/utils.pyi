# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/setup/utils.py (erpnext v16.62.0, GPL-3.0) by its AST, then edited by hand.
# Hand-typed: get_exchange_rate.
from datetime import date
from collections.abc import Generator as _Generator
from contextlib import contextmanager

from typing import TypeVar
_T = TypeVar("_T")
from collections.abc import Mapping, Sequence
from math import isfinite
from urllib.parse import quote
import frappe
import requests
from frappe import _
from frappe.permissions import is_system_user
from frappe.utils import add_days, flt, getdate
from frappe.utils.data import now_datetime
from frappe.utils.nestedset import get_root_of
from erpnext import get_default_company
# utils.py:101: the rate from Currency Exchange or the configured provider; None when a currency is missing, 1 for
# the same currency, 0.0 when no rate is found.
def get_exchange_rate(
	from_currency: str | None,
	to_currency: str | None,
	transaction_date: str | date | None = ...,
	args: str | None = ...,
) -> float | None: ...
def _enable_all_roles_for_admin() -> None: ...
def insert_record(records: Sequence[Mapping[str, object]]) -> None: ...
def identity(x: _T, *args: object, **kwargs: object) -> _T: ...
