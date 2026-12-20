# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_closing_entry/test_pos_closing_entry.py (erpnext v16.62.0, GPL-3.0): the
# test helper the in-house apps import.
from typing import Literal, overload

from erpnext.accounts.doctype.pos_profile.pos_profile import POSProfile
from frappe.core.doctype.user.user import User

# L.994. Makes test@example.com a user with accounting and stock roles and sets it as the session user. With
# do_not_create_pos_profile it returns that user alone (L.1002-1003); otherwise the user and the POS Profile it made
# and saved (L.1010).
@overload
def init_user_and_profile(*, do_not_create_pos_profile: Literal[True, 1], **args: object) -> User: ...
@overload
def init_user_and_profile(*, do_not_create_pos_profile: Literal[False, 0, None] = ..., **args: object) -> tuple[User, POSProfile]: ...
@overload
def init_user_and_profile(*, do_not_create_pos_profile: object, **args: object) -> User | tuple[User, POSProfile]: ...
