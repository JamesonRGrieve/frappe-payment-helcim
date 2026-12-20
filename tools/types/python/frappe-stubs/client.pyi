# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/client.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations where it has them.
from collections.abc import Mapping
from frappe.types import _dict
def get(doctype: str, name: str | int | None = ..., filters: str | list[object] | Mapping[str, object] | None = ..., parent: str | None = ...) -> _dict[str, object]: ...
