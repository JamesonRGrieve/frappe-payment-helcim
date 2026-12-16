# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub of frappe/types/__init__.py (frappe v16.62.2, MIT). Without it `from frappe.types import DF` was
# reportMissingTypeStubs (meta_messaging). DF and frappedict are stubbed beside this file; filter.py is read from
# frappe's own (typed) source. frappe._dict is Frappe's public API despite its underscore (see ../__init__.pyi).
from .filter import FilterSignature as FilterSignature, Filters as Filters, FilterTuple as FilterTuple
from .frappedict import _dict as _dict
