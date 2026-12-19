# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub of frappe/types/frappedict.py (frappe v16.62.2, MIT), as typed there. frappe._dict is Frappe's public API
# despite its underscore: a dict whose keys read and write as attributes.
from collections.abc import Iterable, Mapping
from typing import Self, TypeVar, overload, override

_KT = TypeVar("_KT")
_VT = TypeVar("_VT")

class _dict(dict[_KT, _VT]):
	# frappedict.py assigns dict.get, dict.__setitem__ and dict.__delitem__; written out here so a field read as an
	# attribute is the value type (an unbound dict.get left it partially unknown; FDM, 2026-12-16). A missing key
	# reads as None.
	def __getattr__(self, name: str) -> _VT | None: ...
	def __setattr__(self, name: str, value: _VT) -> None: ...
	def __delattr__(self, name: str) -> None: ...
	__setstate__ = dict.update
	@override
	def __getstate__(self) -> Self: ...
	@overload
	def update(self, m: Mapping[_KT, _VT], /, **kwargs: _VT) -> Self: ...
	@overload
	def update(self, m: Iterable[tuple[_KT, _VT]], /, **kwargs: _VT) -> Self: ...
	@overload
	def update(self, /, **kwargs: _VT) -> Self: ...
	@override
	def copy(self) -> _dict[_KT, _VT]: ...
