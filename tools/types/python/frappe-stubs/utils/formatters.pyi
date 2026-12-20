# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/formatters.py (frappe v16.62.2, MIT): format_value, which frappe/__init__.py
# re-exports as frappe.format. The source leaves its parameters unannotated; types here are read from the body.
from collections.abc import Mapping
from typing import TypeVar, overload

from frappe.core.doctype.docfield.docfield import DocField
from frappe.model.document import Document

_T = TypeVar("_T")

# formatters.py:26. df is a DocField, a mapping with a fieldtype, or the fieldtype's name. A value of a type the
# fieldtype has no formatting for comes back as it is (L.63, 137, 142, 153), so the result is a str or the value's own
# type; None gives "" (L.57-58).
@overload
def format_value(
	value: None,
	df: DocField | Mapping[str, object] | str | None = ...,
	doc: Document | Mapping[str, object] | None = ...,
	currency: str | None = ...,
	translated: bool = ...,
	format: str | None = ...,
) -> str: ...
@overload
def format_value(
	value: _T,
	df: DocField | Mapping[str, object] | str | None = ...,
	doc: Document | Mapping[str, object] | None = ...,
	currency: str | None = ...,
	translated: bool = ...,
	format: str | None = ...,
) -> str | _T: ...
