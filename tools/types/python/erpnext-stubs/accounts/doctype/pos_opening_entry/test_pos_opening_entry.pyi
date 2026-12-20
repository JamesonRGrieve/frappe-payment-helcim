# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_opening_entry/test_pos_opening_entry.py (erpnext v16.62.0, GPL-3.0): the
# test helper the in-house apps import.
from typing import Literal, overload

from erpnext.accounts.doctype.pos_opening_entry.pos_opening_entry import POSOpeningEntry
from erpnext.accounts.doctype.pos_profile.pos_profile import POSProfile
from frappe.types import _dict

# L.153. Submits an opening entry for the profile and user: the document with get_obj (L.167-168), else its as_dict().
@overload
def create_opening_entry(pos_profile: POSProfile, user: str, get_obj: Literal[True, 1]) -> POSOpeningEntry: ...
@overload
def create_opening_entry(pos_profile: POSProfile, user: str, get_obj: Literal[False, 0] = ...) -> _dict[str, object]: ...
@overload
def create_opening_entry(pos_profile: POSProfile, user: str, get_obj: bool | int) -> POSOpeningEntry | _dict[str, object]: ...
