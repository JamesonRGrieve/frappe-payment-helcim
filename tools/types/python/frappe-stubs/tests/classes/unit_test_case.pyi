# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub written from frappe/tests/classes/unit_test_case.py (frappe v16.62.2, MIT). The completeness check (--verifytypes)
# reads only stubs, so without it every test case built on Frappe's had an unknown base class.
# The context managers are attached to the class by context_managers.py (registerAs).
import logging
import unittest
from collections.abc import Callable, Mapping, Sequence
from contextlib import _GeneratorContextManager
from types import ModuleType

from frappe.model.document import Document

logger: logging.Logger
datetime_like_types: tuple[type, ...]

class BaseTestCase:
	@classmethod
	def registerAs[F: Callable[..., object]](cls, _as: Callable[[F], object]) -> Callable[[F], F]: ...

class UnitTestCase(unittest.TestCase, BaseTestCase):
	doctype: str | None
	module: ModuleType
	@classmethod
	def setUpClass(cls) -> None: ...
	def assertQueryEqual(self, first: str, second: str) -> None: ...
	def assertSequenceSubset(
		self, larger: Sequence[object], smaller: Sequence[object], msg: str | None = None
	) -> None: ...
	def assertDocumentEqual(self, expected: Mapping[str, object] | Document, actual: Document) -> None: ...
	@staticmethod
	def normalize_html(code: str) -> str: ...
	@staticmethod
	def normalize_sql(query: str) -> str: ...
	@staticmethod
	def freeze_time(
		time_to_freeze: object, is_utc: bool = False, *args: object, **kwargs: object
	) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def set_user(user: str) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def patch_hooks(overridden_hooks: Mapping[str, object]) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def enable_safe_exec() -> _GeneratorContextManager[None]: ...
	@staticmethod
	def debug_on(*exceptions: type[BaseException]) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def timeout_context(
		seconds: int = 30, error_message: str = "Operation timed out."
	) -> _GeneratorContextManager[None]: ...
	@staticmethod
	def trace_fields[D: Document](
		doc_class: type[D],
		field_name: str | None = None,
		forbidden_values: list[object] | None = None,
		custom_validation: Callable[..., object] | None = None,
		**field_configs: Mapping[str, object],
	) -> _GeneratorContextManager[type[D]]: ...
