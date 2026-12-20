# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub written from frappe/tests/classes/integration_test_case.py (frappe v16.62.2, MIT). The completeness check (--verifytypes)
# reads only stubs, so without it every test case built on Frappe's had an unknown base class.
# The context managers at the end are attached to the class by context_managers.py (registerAs).
import logging
from collections.abc import Mapping
from contextlib import _GeneratorContextManager
from types import MappingProxyType

from .unit_test_case import UnitTestCase

logger: logging.Logger
STUCK_TEST_THRESHOLD: int

class IntegrationTestCase(UnitTestCase):
	TEST_SITE: str
	SHOW_TRANSACTION_COMMIT_WARNINGS: bool
	ADMIN_PASSWORD: str | None
	globalTestRecords: MappingProxyType[str, list[dict[str, object]]]
	@classmethod
	def setUpClass(cls) -> None: ...
	@classmethod
	def tearDownClass(cls) -> None: ...
	def setUp(self) -> None: ...
	def tearDown(self) -> None: ...
	def primary_connection(self) -> _GeneratorContextManager[None]: ...
	def secondary_connection(self) -> _GeneratorContextManager[None]: ...
	def assertQueryCount(
		self, count: int, query_type: tuple[str, ...] | None = None
	) -> _GeneratorContextManager[None]: ...
	def assertRedisCallCounts(self, count: int, *, exact: bool = False) -> _GeneratorContextManager[None]: ...
	def assertRowsRead(self, count: int) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def change_settings(
		doctype: str, settings_dict: Mapping[str, object] | None = None, /, commit: bool = False, **settings: object
	) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def switch_site(site: str) -> _GeneratorContextManager[None]: ...
