# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, hand-typed from frappe/rate_limiter.py (frappe v16.62.2, MIT): the endpoint decorator.
from collections.abc import Callable
from typing import ParamSpec, Protocol, TypeVar

_P = ParamSpec("_P")
_R_co = TypeVar("_R_co", covariant=True)
_R = TypeVar("_R")

# What functools.wraps returns: the limited endpoint, with the plain one under __wrapped__.
class _Limited(Protocol[_P, _R_co]):
	__name__: str
	__qualname__: str
	@property
	def __wrapped__(self) -> Callable[_P, _R_co]: ...
	def __call__(self, *args: _P.args, **kwargs: _P.kwargs) -> _R_co: ...

def rate_limit(
	key: str | None = ...,
	limit: int | Callable[[], int] = ...,
	seconds: int = ...,
	methods: str | list[str] = ...,
	ip_based: bool = ...,
	endpoint: str | None = ...,
	user_based: bool = ...,
) -> Callable[[Callable[_P, _R]], _Limited[_P, _R]]: ...
