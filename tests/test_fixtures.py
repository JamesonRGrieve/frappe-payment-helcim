# SPDX-License-Identifier: AGPL-3.0-or-later
"""The recorded Helcim exchanges the site tests replay, checked outside the bench (a pure suite, no frappe):
every one valid against the Helcim API definitions pinned by sha256 in tools/helcim_api, and every one exactly what tools/gen_fixtures.py
writes."""

from tools import gen_fixtures, validate_fixtures


def test_every_recorded_exchange_is_valid_against_the_published_definitions() -> None:
	assert validate_fixtures.main([]) == 0


def test_the_recorded_exchanges_are_what_gen_fixtures_writes() -> None:
	assert gen_fixtures.check() == []
