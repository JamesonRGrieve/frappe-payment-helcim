# SPDX-License-Identifier: AGPL-3.0-or-later
"""A fake Helcim for the tests: it replays recorded exchanges (``fixtures/<name>.json``, written by
``tools/gen_fixtures.py``), each a request this app makes and Helcim's response to it, and fails the test on any
request no exchange expects. Shape from frappe-payment-square's tests/replay.py."""

import json
from pathlib import Path
from typing import Self, cast

from payment_helcim import helcim_client

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> dict[str, object]:
	return json.loads((FIXTURES / f"{name}.json").read_text())


class Response:
	def __init__(self, status: int, body: object) -> None:
		self.status_code = status
		self._body = body
		self.content: bytes = json.dumps(body).encode() if body is not None else b""

	def json(self) -> object:
		return self._body


class Replay:
	"""A transport (``requests.request``'s signature) serving recorded exchanges, each at most once."""

	def __init__(self, *exchanges: dict[str, object]) -> None:
		self.pending: list[dict[str, object]] = [dict(e) for e in exchanges]

	@classmethod
	def of(cls, *fixture_names: str) -> Self:
		return cls(
			*(e for name in fixture_names for e in cast("list[dict[str, object]]", load(name)["exchanges"]))
		)

	def __call__(
		self,
		method: str,
		url: str,
		*,
		json: helcim_client.Json | None = None,
		headers: dict[str, str] | None = None,
		timeout: float | None = None,
	) -> Response:
		assert timeout, "every Helcim call is bounded by a timeout"
		assert headers and headers.get("api-token"), "every Helcim call carries the account's API token"
		assert url.startswith(helcim_client.API_BASE), url
		call = {"method": method, "path": url[len(helcim_client.API_BASE) :], "request": json}
		for index, exchange in enumerate(self.pending):
			if (exchange["method"], exchange["path"], exchange["request"]) == tuple(call.values()):
				del self.pending[index]
				return Response(cast("int", exchange.get("status", 200)), exchange["response"])
		raise AssertionError(f"Unexpected Helcim call: {call}")

	def assert_done(self) -> None:
		assert not self.pending, f"Helcim calls expected but never made: {self.pending}"


def unreachable(
	method: str,
	url: str,
	*,
	json: helcim_client.Json | None = None,
	headers: dict[str, str] | None = None,
	timeout: float | None = None,
) -> Response:
	"""A transport for a network that never reaches Helcim."""
	raise ConnectionError("network unreachable")
