# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/messages.py (frappe v16.62.2, MIT). frappe/__init__.py star-imports it, so these are
# frappe.msgprint, frappe.throw and the rest. Hand-typed: throw and throw_permission_error never return (they always
# raise; messages.py:139 annotates throw `-> None`).
from collections.abc import Mapping, Sequence
from typing import Literal, NoReturn

type _Indicator = Literal["blue", "green", "orange", "red", "yellow"]

def msgprint(
	msg: str | Sequence[str] | Sequence[Sequence[str]],
	title: str | None = ...,
	raise_exception: bool | type[Exception] | Exception = ...,
	as_table: bool = ...,
	as_list: bool = ...,
	indicator: _Indicator | None = ...,
	alert: bool = ...,
	primary_action: Mapping[str, object] | None = ...,
	is_minimizable: bool = ...,
	wide: bool = ...,
	*,
	realtime: bool = ...,
	allow_dangerous_html: bool = ...,
) -> None: ...
def toast(message: str, indicator: _Indicator | None = ...) -> None: ...
def clear_messages() -> None: ...
def get_message_log() -> list[dict[str, object]]: ...
def clear_last_message() -> None: ...
def throw(
	msg: str | Sequence[str],
	exc: type[Exception] | Exception = ...,
	title: str | None = ...,
	is_minimizable: bool = ...,
	wide: bool = ...,
	as_list: bool = ...,
	primary_action: Mapping[str, object] | None = ...,
	*,
	allow_dangerous_html: bool = ...,
) -> NoReturn: ...
def throw_permission_error() -> NoReturn: ...

__all__ = [
	"clear_last_message",
	"clear_messages",
	"get_message_log",
	"msgprint",
	"throw",
	"throw_permission_error",
	"toast",
]
