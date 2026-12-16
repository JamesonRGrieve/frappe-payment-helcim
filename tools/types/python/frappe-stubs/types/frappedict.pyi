# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub of frappe/types/frappedict.py (frappe v16.62.2, MIT), as typed there. frappe._dict is Frappe's public API
# despite its underscore: a dict whose keys read and write as attributes.
from collections.abc import Iterable, Mapping
from typing import Self, TypeVar, overload, override

_KT = TypeVar("_KT")
_VT = TypeVar("_VT")

class _dict(dict[_KT, _VT]):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__
	__delattr__ = dict.__delitem__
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
