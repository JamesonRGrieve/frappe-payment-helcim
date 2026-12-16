# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, hand-typed from frappe/rate_limiter.py (frappe v16.62.2, MIT): the endpoint decorator.
from collections.abc import Callable
from typing import TypeVar

_F = TypeVar("_F", bound=Callable[..., object])

def rate_limit(
	key: str | None = ...,
	limit: int | Callable[[], int] = ...,
	seconds: int = ...,
	methods: str | list[str] = ...,
	ip_based: bool = ...,
	endpoint: str | None = ...,
	user_based: bool = ...,
) -> Callable[[_F], _F]: ...
