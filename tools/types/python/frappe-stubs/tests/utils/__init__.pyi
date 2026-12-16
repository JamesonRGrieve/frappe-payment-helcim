# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from frappe/tests/utils/__init__.py (frappe v16.62.2, MIT), then edited by hand. Without it
# `from frappe.tests.utils import FrappeTestCase` was reportMissingTypeStubs (meta_messaging). FrappeTestCase is built
# at run time by frappe.deprecation_dumpster.get_tests_CompatFrappeTestCase(); its class is typed here from that
# function's body. Frappe deprecates it for frappe.tests.UnitTestCase and IntegrationTestCase (removal in v17).
import logging
import unittest
from collections.abc import Callable, Generator, Sequence
from contextlib import contextmanager
from typing import Any, ClassVar

from _typeshed import Incomplete

from frappe.deprecation_dumpster import (
	tests_change_settings as change_settings,
	tests_debug_on as debug_on,
	tests_patch_hooks as patch_hooks,
	tests_timeout as timeout,
)
from frappe.model.document import Document

from .generators import (
	get_missing_records_doctypes as get_missing_records_doctypes,
	get_missing_records_module_overrides as get_missing_records_module_overrides,
	get_modules as get_modules,
	load_test_records_for as load_test_records_for,
	make_test_objects as make_test_objects,
	make_test_records as make_test_records,
	make_test_records_for_doctype as make_test_records_for_doctype,
)

__all__ = [
	"FrappeTestCase",
	"change_settings",
	"check_orpahned_doctypes",
	"debug_on",
	"get_missing_records_doctypes",
	"get_missing_records_module_overrides",
	"get_modules",
	"load_test_records_for",
	"logger",
	"make_test_objects",
	"make_test_records",
	"make_test_records_for_doctype",
	"patch_hooks",
	"timeout",
	"toggle_test_mode",
	"wait_for_job",
	"whitelist_for_tests",
]

logger: logging.Logger

def wait_for_job(job_id: str, wait_timeout: float = ...) -> None: ...
def whitelist_for_tests[F: Callable[..., Any]](**whitelist_kwargs: Incomplete) -> Callable[[F], F]: ...
def check_orpahned_doctypes() -> None: ...
def toggle_test_mode(enable: bool) -> None: ...

class FrappeTestCase(unittest.TestCase):
	TEST_SITE: ClassVar[str]
	ADMIN_PASSWORD: ClassVar[str]
	SHOW_TRANSACTION_COMMIT_WARNINGS: ClassVar[bool]
	@classmethod
	def setUpClass(cls) -> None: ...
	def assertSequenceSubset(self, larger: Sequence[Any], smaller: Sequence[Any], msg: str | None = ...) -> None: ...
	def assertDocumentEqual(self, expected: dict[str, Any] | Document, actual: Document) -> None: ...
	def normalize_html(self, code: str) -> str: ...
	def normalize_sql(self, query: str) -> str: ...
	@contextmanager
	def primary_connection(self) -> Generator[None]: ...
	@contextmanager
	def secondary_connection(self) -> Generator[None]: ...
	def assertQueryEqual(self, first: str, second: str) -> None: ...
	@contextmanager
	def assertQueryCount(self, count: int) -> Generator[None]: ...
	@contextmanager
	def assertRedisCallCounts(self, count: int) -> Generator[None]: ...
	@contextmanager
	def assertRowsRead(self, count: int) -> Generator[None]: ...
	@classmethod
	def enable_safe_exec(cls) -> None: ...
	@contextmanager
	def set_user(self, user: str) -> Generator[None]: ...
	@contextmanager
	def switch_site(self, site: str) -> Generator[None]: ...
	@contextmanager
	def freeze_time(self, time_to_freeze: Any, is_utc: bool = ..., *args: Any, **kwargs: Any) -> Generator[None]: ...
