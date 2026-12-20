# SPDX-License-Identifier: AGPL-3.0-or-later
"""Validates every recorded Helcim exchange the tests replay (payment_helcim/tests/fixtures/*.json) against
Helcim's own API definitions: each request body against its operation's request schema (a GET takes none), and
each response against the schema for its status (the operation's ``default``, Helcim's ``{"errors": [...]}``,
for a failure). A fixture can't invent a field, an operation or a status.

Helcim publishes no downloadable API document; each devdocs.helcim.com reference page embeds its operation's
OpenAPI 3.0 definition as a JSON block. ``--refresh`` (run by hand, never by CI) fetches the pages, extracts the
definitions into tools/helcim_api/<page>.json and records in tools/helcim_api/pins.json each page's URL, the
sha256 of the page and of the extracted definition, and the date checked. Without it, this reads only those
committed bytes and refuses a definition whose sha256 is not the pinned one, so a page Helcim moves or edits
changes nothing here until it is refreshed on purpose.

usage: python3 -m tools.validate_fixtures [--refresh]   (stdlib only)"""

from __future__ import annotations

import datetime
import hashlib
import http.client
import json
import re
import sys
import urllib.parse
from http import HTTPStatus
from pathlib import Path
from typing import cast

from tools.openapi import ApiSpec, OpenApiValidator, Schema

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "payment_helcim" / "tests" / "fixtures"
DEFINITIONS = Path(__file__).resolve().parent / "helcim_api"
PINS = DEFINITIONS / "pins.json"
REFERENCE = "https://devdocs.helcim.com/reference/{page}.md"
# The operations helcim_client calls, by reference page.
PAGES = (
	"checkout-init",
	"capture",
	"reverse",
	"refund",
	"getcardtransaction",
	"connectiontest",
	"purchase",
	"getcardtransactions",
	"getcustomers",
	"getcustomercards",
	"deletecustomercard",
	"startpurchase",
	"startrefund",
)
JSON_BLOCK = re.compile(r"```json\n(.*?)\n```", re.S)
FETCH_TIMEOUT_SECONDS = 60
# devdocs.helcim.com answers a request with no browser-like user agent with 403.
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) frappe-payment-helcim validate_fixtures"


def sha256(data: bytes) -> str:
	return hashlib.sha256(data).hexdigest()


def fetch_https(url: str) -> bytes:
	"""GET an https URL. http.client's HTTPSConnection can speak nothing else, so no file: or other scheme
	can be opened."""
	parts = urllib.parse.urlsplit(url)
	if parts.scheme != "https" or not parts.hostname:
		raise ValueError(f"Not an https URL: {url}")
	connection = http.client.HTTPSConnection(parts.hostname, parts.port, timeout=FETCH_TIMEOUT_SECONDS)
	try:
		connection.request(
			"GET", parts.path + (f"?{parts.query}" if parts.query else ""), headers={"User-Agent": USER_AGENT}
		)
		response = connection.getresponse()
		body = response.read()
	finally:
		connection.close()
	if response.status != HTTPStatus.OK:
		raise OSError(f"{url}: HTTP {response.status}")
	return body


def refresh() -> int:
	pins: dict[str, dict[str, str]] = {}
	for page in PAGES:
		url = REFERENCE.format(page=page)
		body = fetch_https(url)
		found = JSON_BLOCK.search(body.decode())
		if not found:
			sys.stderr.write(f"{url}: no JSON definition block\n")
			return 1
		definition = (json.dumps(json.loads(found.group(1)), indent=1) + "\n").encode()
		(DEFINITIONS / f"{page}.json").write_bytes(definition)
		pins[page] = {
			"url": url,
			"page_sha256": sha256(body),
			"definition_sha256": sha256(definition),
			"checked": datetime.date.today().isoformat(),
		}
	PINS.write_text(json.dumps(pins, indent=1) + "\n")
	sys.stdout.write(f"{len(pins)} Helcim definitions refreshed into {DEFINITIONS.relative_to(ROOT)}\n")
	return 0


def definitions() -> tuple[list[ApiSpec], list[str]]:
	"""Each pinned page's definition, and an error for each one whose bytes are not the pinned ones."""
	pins = json.loads(PINS.read_text())
	specs: list[ApiSpec] = []
	errors: list[str] = []
	for page in PAGES:
		data = (DEFINITIONS / f"{page}.json").read_bytes()
		if sha256(data) != pins[page]["definition_sha256"]:
			errors.append(f"tools/helcim_api/{page}.json is not the definition pinned in pins.json")
			continue
		specs.append(ApiSpec.of(json.loads(data), ""))
	return specs, errors


def check_exchange(specs: list[ApiSpec], where: str, exchange: dict[str, object]) -> list[str]:
	method, address = cast("str", exchange["method"]), urllib.parse.urlsplit(cast("str", exchange["path"]))
	path = address.path
	status = cast("int", exchange.get("status", 200))
	spec = next((s for s in specs if s.operation(method, path) is not None), None)
	if spec is None:
		return [f"{where}: {method} {path} is not a Helcim operation"]
	validator = OpenApiValidator(spec.schemas, spec.ref_prefix, complete_objects=False)
	parameters = spec.query_parameters(method, path)
	errors = [
		f"{where}: {name} is not a parameter of {method} {path}"
		for name, _value in urllib.parse.parse_qsl(address.query)
		if name not in parameters
	]
	request, schema = exchange.get("request"), spec.request_schema(method, path)
	if request is None and schema is not None:
		errors.append(f"{where}: {method} {path} takes a JSON body")
	elif request is not None and schema is None:
		errors.append(f"{where}: {method} {path} takes no JSON body")
	elif request is not None:
		request_schema: Schema = cast("Schema", schema)
		errors += [f"{where} request: {e}" for e in validator.validate(request, request_schema)]
	response_schema = spec.response_schema(method, path, status)
	if status in (HTTPStatus.ACCEPTED, HTTPStatus.NO_CONTENT) and exchange["response"] is None:
		pass
	elif response_schema is None:
		errors.append(f"{where}: {method} {path} documents no JSON response for {status}")
	else:
		found = validator.validate(exchange["response"], response_schema)
		errors += [f"{where} response: {e}" for e in found]
	return errors


def main(argv: list[str]) -> int:
	if "--refresh" in argv:
		return refresh()
	specs, errors = definitions()
	count = 0
	for fixture in sorted(FIXTURES.glob("*.json")):
		for index, exchange in enumerate(json.loads(fixture.read_text())["exchanges"]):
			errors += check_exchange(specs, f"{fixture.name}[{index}]", exchange)
			count += 1
	for error in errors:
		sys.stderr.write(error + "\n")
	sys.stdout.write(f"{count} recorded Helcim requests and responses checked, {len(errors)} errors\n")
	return 1 if errors else 0


if __name__ == "__main__":
	raise SystemExit(main(sys.argv[1:]))
