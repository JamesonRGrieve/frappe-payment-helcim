# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from frappe/database/database.py (frappe v16.62.2, MIT) by its AST, then edited by hand.
# Hand-typed here: sql, get_value, get_values, get_single_value, set_value, set_single_value, get_singles_dict,
# exists, count, delete, commit, rollback, savepoint, escape and the transaction callback managers. `FieldValue`,
# `Filters`, `Row`, `QueryText`, `SqlQuery` and `SqlValues` are stub-only names: import them under TYPE_CHECKING
# only.
import datetime
from collections.abc import Generator as _Generator
from collections.abc import Mapping
from contextlib import contextmanager
from typing import Protocol, overload

from types import UnionType
from collections.abc import Callable
from logging import Logger

type FieldValue = str | int | float | datetime.date | datetime.timedelta
"""A stored field value as frappe returns it (MariaDB gives Decimal back as float; datetime is a date)."""
type Filters = str | int | Mapping[str, object] | Sequence[object] | None
"""A document name, a {field: value or [operator, value]} map, or a list of [field, operator, value] rows."""
type Row = _dict[str, FieldValue | None]
"""One row as a frappe._dict (as_dict=True, get_all/get_list fields=)."""


class QueryText(Protocol):
	"""A frappe.qb query (a pypika QueryBuilder), as sql takes it: anything that renders its SQL."""

	def get_sql(self) -> str: ...


# frappe's own `Query` and `QueryValues` (frappe/database/utils.py) name untyped pypika classes and bare
# containers, so sql's type was partially unknown in every app that calls it (FDM, 2026-12-16). These are fully
# known.
type SqlQuery = str | QueryText
"""A SQL string, or a frappe.qb query."""
type SqlValues = Sequence[object] | Mapping[str, object] | None
"""Positional values (tuple or list) for %s, or a {name: value} map for %(name)s."""
import itertools
import json
import random
import re
import string
import traceback
import warnings
from collections.abc import Iterable, Sequence
from contextlib import contextmanager, suppress
from time import time
from typing import TYPE_CHECKING, Any, Literal
from pypika.queries import QueryBuilder, Table
import frappe
import frappe.defaults
from frappe import _, _dict
from frappe.database.utils import DefaultOrderBy, EmptyQueryValues, FallBackDateTimeStr, FilterValue, LazyMogrify, convert_to_value, get_doctype_sort_info, get_query_type, is_query_type
from frappe.exceptions import DoesNotExistError, ImplicitCommitError
from frappe.monitor import TRACE_ID_PATTERN, get_trace_id
from frappe.query_builder import Case
from frappe.query_builder.functions import Count
from frappe.utils import CallbackManager, cint, get_datetime, get_table_name, getdate, now, recursive_defaultdict, sbool
from frappe.utils import cast as cast_fieldtype
from sqlite3 import Connection as SQLiteConnection
from sqlite3 import Cursor as SQLiteCursor
from MySQLdb.connections import Connection as MySQLdbConnection
from MySQLdb.cursors import Cursor as MySQLdbCursor
from psycopg2 import connection as PostgresConnection
from psycopg2 import cursor as PostgresCursor
from pymysql.connections import Connection as MariadbConnection
from pymysql.cursors import Cursor as MariadbCursor
ALLOWED_TYPES_FOR_VALUES: UnionType
IFNULL_PATTERN: re.Pattern[str]
INDEX_PATTERN: re.Pattern[str]
SINGLE_WORD_PATTERN: re.Pattern[str]
MULTI_WORD_PATTERN: re.Pattern[str]
DDL_QUERY_TYPES: frozenset[str]
IMPLICIT_COMMIT_QUERY_TYPES: frozenset[str]
CREATE_OR_DROP: frozenset[str]
COMMIT_OR_ROLLBACK: frozenset[str]
WRITE_QUERY_TYPES: frozenset[str]
QUERY_TYPES_FOR_LOG_TOUCHED_TABLES: frozenset[str]
SQL_ITERATOR_BATCH_SIZE: int
TRANSACTION_DISABLED_MSG: str
class Database:
	VARCHAR_LEN: int
	MAX_COLUMN_LENGTH: int
	OPTIONAL_COLUMNS: tuple[str, ...]
	DEFAULT_SHORTCUTS: tuple[str, ...]
	STANDARD_VARCHAR_COLUMNS: tuple[str, ...]
	DEFAULT_COLUMNS: tuple[str, ...]
	CHILD_TABLE_COLUMNS: tuple[str, ...]
	MAX_WRITES_PER_TRANSACTION: int
	class InvalidColumnName(frappe.ValidationError):
		...
	def __init__(self, socket: str | None = ..., host: str | None = ..., user: str | None = ..., password: str | None = ..., port: int | str | None = ..., cur_db_name: str | None = ...) -> None: ...
	def connect(self) -> None: ...
	def get_execution_timeout(self) -> float: ...
	def use(self, db_name: str) -> None: ...
	def _transform_query(self, query: SqlQuery, values: SqlValues) -> tuple: ...
	def _transform_result(self, result: list[tuple[Any, ...]] | tuple[tuple[Any, ...], ...]) -> tuple[tuple[Any, ...], ...]: ...
	def _clean_up(self) -> None: ...
	# database.py:200. as_dict gives frappe._dict rows, as_list lists, pluck the first column, otherwise tuples.
	@overload
	def sql(
		self,
		query: SqlQuery,
		values: SqlValues = ...,
		*,
		as_dict: Literal[True, 1],
		as_list: Literal[False, 0] = ...,
		debug: bool | int = ...,
		ignore_ddl: bool | int = ...,
		auto_commit: bool | int = ...,
		update: Mapping[str, object] | None = ...,
		explain: bool = ...,
		run: Literal[True] = ...,
		pluck: Literal[False] = ...,
		as_iterator: Literal[False] = ...,
	) -> list[Row]: ...
	@overload
	def sql(
		self,
		query: SqlQuery,
		values: SqlValues = ...,
		*,
		as_dict: Literal[False, 0] = ...,
		as_list: Literal[True, 1],
		debug: bool | int = ...,
		ignore_ddl: bool | int = ...,
		auto_commit: bool | int = ...,
		update: Mapping[str, object] | None = ...,
		explain: bool = ...,
		run: Literal[True] = ...,
		pluck: Literal[False] = ...,
		as_iterator: Literal[False] = ...,
	) -> list[list[FieldValue | None]]: ...
	@overload
	def sql(
		self,
		query: SqlQuery,
		values: SqlValues = ...,
		*,
		as_dict: Literal[False, 0] = ...,
		as_list: Literal[False, 0] = ...,
		debug: bool | int = ...,
		ignore_ddl: bool | int = ...,
		auto_commit: bool | int = ...,
		update: Mapping[str, object] | None = ...,
		explain: bool = ...,
		run: Literal[True] = ...,
		pluck: Literal[True],
		as_iterator: Literal[False] = ...,
	) -> list[FieldValue | None]: ...
	@overload
	def sql(
		self,
		query: SqlQuery,
		values: SqlValues = ...,
		*,
		as_dict: Literal[False, 0] = ...,
		as_list: Literal[False, 0] = ...,
		debug: bool | int = ...,
		ignore_ddl: bool | int = ...,
		auto_commit: bool | int = ...,
		update: Mapping[str, object] | None = ...,
		explain: bool = ...,
		run: Literal[True] = ...,
		pluck: Literal[False] = ...,
		as_iterator: Literal[False] = ...,
	) -> tuple[tuple[FieldValue | None, ...], ...]: ...
	@overload
	def sql(
		self,
		query: SqlQuery,
		values: SqlValues = ...,
		*,
		as_dict: bool | int = ...,
		as_list: bool | int = ...,
		debug: bool | int = ...,
		ignore_ddl: bool | int = ...,
		auto_commit: bool | int = ...,
		update: Mapping[str, object] | None = ...,
		explain: bool = ...,
		run: bool = ...,
		pluck: bool = ...,
		as_iterator: bool = ...,
	) -> object: ...
	def _log_query(self, mogrified_query: str, query_type: str, debug: bool = ..., unmogrified_query: str = ...) -> None: ...
	def log_query(self, query: str, query_type: str, values: SqlValues = ..., debug: bool = ...) -> str: ...
	def lazy_mogrify(self, query: SqlQuery, values: SqlValues) -> LazyMogrify: ...
	def sql_list(self, query: SqlQuery, values: SqlValues = ..., debug: bool = ..., **kwargs: object) -> list[FieldValue | None]: ...
	def sql_ddl(self, query: SqlQuery, debug: bool = ...) -> None: ...
	def get(self, doctype: str, filters: Filters = ..., as_dict: bool = ..., cache: bool = ...) -> Row | None: ...
	# database.py:536. One field gives its value, a list of fields a tuple, as_dict a frappe._dict; None when no row
	# matches. A one-item list gives the bare value at run time: name a single field as a str.
	@overload
	def get_value(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str = ...,
		ignore: bool = ...,
		as_dict: Literal[False, 0] = ...,
		debug: bool = ...,
		order_by: str | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		*,
		run: Literal[True] = ...,
		pluck: bool = ...,
		distinct: bool = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> FieldValue | None: ...
	@overload
	def get_value(
		self,
		doctype: str,
		filters: Filters,
		fieldname: list[str] | tuple[str, ...],
		ignore: bool = ...,
		as_dict: Literal[False, 0] = ...,
		debug: bool = ...,
		order_by: str | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		*,
		run: Literal[True] = ...,
		pluck: bool = ...,
		distinct: bool = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> tuple[FieldValue | None, ...] | None: ...
	@overload
	def get_value(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str | list[str] | tuple[str, ...] = ...,
		ignore: bool = ...,
		*,
		as_dict: Literal[True, 1],
		debug: bool = ...,
		order_by: str | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		run: Literal[True] = ...,
		pluck: bool = ...,
		distinct: bool = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> Row | None: ...
	@overload
	def get_value(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str | list[str] | tuple[str, ...] = ...,
		ignore: bool = ...,
		as_dict: bool | int = ...,
		debug: bool = ...,
		order_by: str | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		*,
		run: bool = ...,
		pluck: bool = ...,
		distinct: bool = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> object: ...
	# database.py:614.
	@overload
	def get_values(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str | list[str] | tuple[str, ...] = ...,
		ignore: bool = ...,
		*,
		as_dict: Literal[True, 1],
		debug: bool = ...,
		order_by: str | None = ...,
		update: Mapping[str, object] | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		run: Literal[True] = ...,
		pluck: Literal[False] = ...,
		distinct: bool = ...,
		limit: int | None = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> list[Row]: ...
	@overload
	def get_values(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str | list[str] | tuple[str, ...] = ...,
		ignore: bool = ...,
		as_dict: Literal[False, 0] = ...,
		debug: bool = ...,
		order_by: str | None = ...,
		update: Mapping[str, object] | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		*,
		run: Literal[True] = ...,
		pluck: Literal[False] = ...,
		distinct: bool = ...,
		limit: int | None = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> list[tuple[FieldValue | None, ...]]: ...
	@overload
	def get_values(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str | list[str] | tuple[str, ...] = ...,
		ignore: bool = ...,
		as_dict: Literal[False, 0] = ...,
		debug: bool = ...,
		order_by: str | None = ...,
		update: Mapping[str, object] | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		*,
		run: Literal[True] = ...,
		pluck: Literal[True],
		distinct: bool = ...,
		limit: int | None = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> list[FieldValue | None]: ...
	@overload
	def get_values(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str | list[str] | tuple[str, ...] = ...,
		ignore: bool = ...,
		as_dict: bool | int = ...,
		debug: bool = ...,
		order_by: str | None = ...,
		update: Mapping[str, object] | None = ...,
		cache: bool = ...,
		for_update: bool = ...,
		*,
		run: bool = ...,
		pluck: bool = ...,
		distinct: bool = ...,
		limit: int | None = ...,
		skip_locked: bool = ...,
		wait: bool = ...,
	) -> object: ...
	# database.py:801. Stored values are text unless cast=True converts them by fieldtype.
	@overload
	def get_singles_dict(
		self, doctype: str, debug: bool = ..., *, for_update: bool = ..., cast: Literal[False] = ...
	) -> _dict[str, str | None]: ...
	@overload
	def get_singles_dict(
		self, doctype: str, debug: bool = ..., *, for_update: bool = ..., cast: Literal[True]
	) -> _dict[str, FieldValue | None]: ...
	# database.py:840, frappe.get_all and frappe.get_list.
	@staticmethod
	@overload
	def get_all(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: Literal["name"],
		as_list: Literal[False] = ...,
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[str]: ...
	@staticmethod
	@overload
	def get_all(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: str,
		as_list: Literal[False] = ...,
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[FieldValue | None]: ...
	@staticmethod
	@overload
	def get_all(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: None = ...,
		as_list: Literal[True],
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[tuple[FieldValue | None, ...]]: ...
	@staticmethod
	@overload
	def get_all(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: None = ...,
		as_list: Literal[False] = ...,
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[Row]: ...
	@staticmethod
	@overload
	def get_all(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: str | None = ...,
		as_list: bool = ...,
		run: bool = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[object] | str: ...
	@staticmethod
	@overload
	def get_list(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: Literal["name"],
		as_list: Literal[False] = ...,
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[str]: ...
	@staticmethod
	@overload
	def get_list(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: str,
		as_list: Literal[False] = ...,
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[FieldValue | None]: ...
	@staticmethod
	@overload
	def get_list(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: None = ...,
		as_list: Literal[True],
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[tuple[FieldValue | None, ...]]: ...
	@staticmethod
	@overload
	def get_list(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: None = ...,
		as_list: Literal[False] = ...,
		run: Literal[True] = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[Row]: ...
	@staticmethod
	@overload
	def get_list(
		doctype: str,
		filters: Filters = ...,
		*,
		pluck: str | None = ...,
		as_list: bool = ...,
		run: bool = ...,
		fields: str | Sequence[str] | None = ...,
		or_filters: Filters = ...,
		group_by: str | None = ...,
		order_by: str | None = ...,
		limit: int | None = ...,
		offset: int | None = ...,
		limit_start: int = ...,
		limit_page_length: int | None = ...,
		with_childnames: bool = ...,
		debug: bool = ...,
		ignore_permissions: bool = ...,
		user: str | None = ...,
		with_comment_count: bool = ...,
		join: str = ...,
		distinct: bool = ...,
		start: int | None = ...,
		page_length: int | None = ...,
		ignore_ifnull: bool = ...,
		save_user_settings: bool = ...,
		save_user_settings_fields: bool = ...,
		update: Mapping[str, object] | None = ...,
		user_settings: str | Mapping[str, object] | None = ...,
		reference_doctype: str | None = ...,
		strict: bool = ...,
		ignore_ddl: bool = ...,
		parent_doctype: str | None = ...,
		ignore_user_permissions: bool = ...,
	) -> list[object] | str: ...
	@staticmethod
	def _get_update_dict(fieldname: str | Mapping[str, object], value: Any, *, modified: str, modified_by: str, update_modified: bool) -> dict[str, Any]: ...
	# database.py:862.
	def set_single_value(
		self,
		doctype: str,
		fieldname: str | Mapping[str, object],
		value: object = ...,
		*,
		modified: str | None = ...,
		modified_by: str | None = ...,
		update_modified: bool = ...,
		debug: bool = ...,
	) -> None: ...
	# database.py:897. The value cast by its fieldtype, None when unset.
	def get_single_value(
		self, doctype: str, fieldname: str, cache: bool = ..., *, debug: bool = ..., for_update: bool = ..., run: bool = ...
	) -> FieldValue | None: ...
	def get_singles_value(self, *args: object, **kwargs: object) -> FieldValue | None: ...
	# database.py:953. `field` may be a {field: value} map, with `val` left out.
	def set_value(
		self,
		dt: str,
		dn: Filters,
		field: str | Mapping[str, object],
		val: object = ...,
		modified: str | None = ...,
		modified_by: str | None = ...,
		update_modified: bool = ...,
		debug: bool = ...,
	) -> None: ...
	@staticmethod
	def _build_and_run_bulk_update_query(doctype: str, doc_updates: Mapping[str, Mapping[str, object]], modified_dict: Mapping[str, object] | None = ..., debug: bool = ...) -> None: ...
	def get_default(self, key: str, parent: str = ...) -> object: ...
	@staticmethod
	def set_default(key: str, val: object, parent: str = ..., parenttype: str | None = ...) -> None: ...
	@staticmethod
	def get_defaults(key: str | None = ..., parent: str = ...) -> object: ...
	def begin(self, *, read_only: bool = ...) -> None: ...
	@contextmanager
	def read_only(self) -> _Generator[_Generator[None]]: ...
	def _set_session_read_only(self, read_only: bool) -> None: ...
	def commit(self, *, chain: bool = ...) -> None: ...
	def rollback(self, *, save_point: str | None = ..., chain: bool = ...) -> None: ...
	def savepoint(self, save_point: str) -> None: ...
	def release_savepoint(self, save_point: str) -> None: ...
	def table_exists(self, doctype: str, cached: bool = ...) -> bool: ...
	def has_table(self, doctype: str) -> bool: ...
	# database.py:1317. The matching document's name, or None. Typed str as frappe types Document.name (DF.Data),
	# though an autoincrement doctype's name is an int at run time.
	def exists(
		self, dt: str | Mapping[str, object], dn: Filters = ..., cache: bool = ..., *, debug: bool = ...
	) -> str | None: ...
	# database.py:1352.
	def count(
		self, dt: str, filters: Filters = ..., debug: bool = ..., cache: bool = ..., distinct: bool = ...
	) -> int: ...
	def _estimate_count(self, table: str) -> int: ...
	def estimate_count(self, doctype: str) -> int: ...
	@staticmethod
	def format_date(date: str | datetime.date) -> str: ...
	@staticmethod
	def format_datetime(datetime: str | datetime.datetime | None) -> str: ...
	def get_table_columns(self, doctype: str) -> list[str]: ...
	def has_column(self, doctype: str, column: str) -> bool: ...
	def has_index(self, table_name: str, index_name: str) -> None: ...
	def add_index(self, doctype: str, fields: Sequence[str], index_name: str | None = ...) -> None: ...
	def add_unique(self, doctype: str, fields: Sequence[str], constraint_name: str | None = ...) -> None: ...
	@staticmethod
	def get_index_name(fields: Sequence[str]) -> str: ...
	def close(self) -> None: ...
	@staticmethod
	def escape(s: str, percent: bool = ...) -> str: ...
	is_column_missing: Callable[[Exception], bool]
	# database.py:1502. Runs DELETE with no document hooks.
	def delete(
		self, doctype: str, filters: Mapping[str, object] | Sequence[object] | None = ..., debug: bool = ..., **kwargs: object
	) -> object: ...
	def truncate(self, doctype: str) -> None: ...
	def bulk_insert(self, doctype: str, fields: list[str], values: Iterable[Sequence[Any]], ignore_duplicates: bool = ..., *, chunk_size: int = ...) -> None: ...
	def get_row_size(self, doctype: str) -> int: ...
	socket: str | None
	host: str | None
	port: int | str | None
	user: str | None
	password: str | None
	cur_db_name: str | None
	_conn: MySQLdbConnection | MariadbConnection | PostgresConnection | SQLiteConnection
	transaction_writes: int
	auto_commit_on_many_writes: int
	value_cache: dict[str, object]
	logger: Logger
	before_commit: CallbackManager
	after_commit: CallbackManager
	before_rollback: CallbackManager
	after_rollback: CallbackManager
	in_read_only_transaction: bool
	_cursor: MySQLdbCursor | MariadbCursor | PostgresCursor | SQLiteCursor
@contextmanager
def savepoint(catch: type | tuple[type, ...] = ...) -> _Generator[_Generator[None]]: ...
def get_query_execution_timeout() -> int: ...
def get_print_sql_flag() -> bool: ...
