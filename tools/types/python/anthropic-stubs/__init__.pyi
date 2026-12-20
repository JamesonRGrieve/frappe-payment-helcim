# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of the anthropic SDK (>=2.12,<3, MIT), an optional package no bench installs: only what partout's vision
# backend uses.
from collections.abc import Mapping, Sequence

class APIError(Exception):
	message: str

class APIConnectionError(APIError): ...

class APIStatusError(APIError):
	status_code: int

class AuthenticationError(APIStatusError): ...
class RateLimitError(APIStatusError): ...

class _StopDetails:
	category: str | None

class _ContentBlock:
	type: str
	text: str

class _Message:
	stop_reason: str | None
	stop_details: _StopDetails | None
	content: list[_ContentBlock]

class _Messages:
	def create(
		self,
		*,
		model: str,
		max_tokens: int,
		messages: Sequence[Mapping[str, object]],
		system: str = ...,
		betas: Sequence[str] = ...,
		fallbacks: object = ...,
		output_config: Mapping[str, object] = ...,
	) -> _Message: ...

class _Beta:
	messages: _Messages

class Anthropic:
	beta: _Beta
	def __init__(self, *, api_key: str | None = ..., timeout: float | None = ...) -> None: ...
