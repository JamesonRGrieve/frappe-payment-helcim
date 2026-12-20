# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/commands/__init__.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Callable
from typing import Concatenate, ParamSpec, TypeVar

from frappe.types import _dict

_P = ParamSpec("_P")
_R = TypeVar("_R")

# commands/__init__.py:53. The first site of the bench context; None, or SiteNotSpecifiedError when raise_err.
def get_site(context: object, raise_err: bool = ...) -> str | None: ...
# commands/__init__.py:17. Wraps a command: click supplies its context, and the command receives the bench context
# (ctx.obj, a _dict with sites, force, verbose, profile) in its place, followed by the click arguments.
def pass_context(f: Callable[Concatenate[_dict[str, object], _P], _R]) -> Callable[_P, _R]: ...
