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

from _typeshed import Incomplete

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
ALLOWED_TYPES_FOR_VALUES: Incomplete
IFNULL_PATTERN: Incomplete
INDEX_PATTERN: Incomplete
SINGLE_WORD_PATTERN: Incomplete
MULTI_WORD_PATTERN: Incomplete
DDL_QUERY_TYPES: Incomplete
IMPLICIT_COMMIT_QUERY_TYPES: Incomplete
CREATE_OR_DROP: Incomplete
COMMIT_OR_ROLLBACK: Incomplete
WRITE_QUERY_TYPES: Incomplete
QUERY_TYPES_FOR_LOG_TOUCHED_TABLES: Incomplete
SQL_ITERATOR_BATCH_SIZE: int
TRANSACTION_DISABLED_MSG: str
class Database:
	VARCHAR_LEN: int
	MAX_COLUMN_LENGTH: int
	OPTIONAL_COLUMNS: Incomplete
	DEFAULT_SHORTCUTS: Incomplete
	STANDARD_VARCHAR_COLUMNS: Incomplete
	DEFAULT_COLUMNS: Incomplete
	CHILD_TABLE_COLUMNS: Incomplete
	MAX_WRITES_PER_TRANSACTION: int
	class InvalidColumnName(frappe.ValidationError):
		...
	def __init__(self, socket: Incomplete = ..., host: Incomplete = ..., user: Incomplete = ..., password: Incomplete = ..., port: Incomplete = ..., cur_db_name: Incomplete = ...) -> None: ...
	def setup_type_map(self) -> Incomplete: ...
	def connect(self) -> Incomplete: ...
	def set_execution_timeout(self, seconds: float) -> Incomplete: ...
	def get_execution_timeout(self) -> float: ...
	@contextmanager
	def execution_timeout(self, seconds: float) -> _Generator[Incomplete]: ...
	def use(self, db_name: Incomplete) -> Incomplete: ...
	def get_connection(self) -> Incomplete: ...
	def get_database_size(self) -> Incomplete: ...
	def _transform_query(self, query: SqlQuery, values: SqlValues) -> tuple: ...
	def _transform_result(self, result: list[tuple] | tuple[tuple]) -> tuple[tuple]: ...
	def _clean_up(self) -> Incomplete: ...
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
	def _return_as_iterator(self, *, pluck: Incomplete, as_dict: Incomplete, as_list: Incomplete, update: Incomplete) -> Incomplete: ...
	def execute_query(self, query: Incomplete, values: Incomplete = ...) -> Incomplete: ...
	def _log_query(self, mogrified_query: str, query_type: str, debug: bool = ..., unmogrified_query: str = ...) -> None: ...
	def log_query(self, query: str, query_type: str, values: SqlValues = ..., debug: bool = ...) -> str: ...
	def mogrify(self, query: SqlQuery, values: SqlValues) -> Incomplete: ...
	def lazy_mogrify(self, query: SqlQuery, values: SqlValues) -> LazyMogrify: ...
	def explain_query(self, query: Incomplete, values: Incomplete = ...) -> Incomplete: ...
	def sql_list(self, query: Incomplete, values: Incomplete = ..., debug: Incomplete = ..., **kwargs: Incomplete) -> Incomplete: ...
	def sql_ddl(self, query: Incomplete, debug: Incomplete = ...) -> Incomplete: ...
	def check_transaction_status(self, query: str, query_type: str | None = ...) -> Incomplete: ...
	def check_implicit_commit(self, query: str, query_type: str) -> Incomplete: ...
	def fetch_as_dict(self, result: Incomplete) -> list[_dict]: ...
	@staticmethod
	def clear_db_table_cache(query_type: str) -> Incomplete: ...
	def get_description(self) -> Incomplete: ...
	@staticmethod
	def convert_to_lists(res: Incomplete) -> Incomplete: ...
	def get(self, doctype: Incomplete, filters: Incomplete = ..., as_dict: Incomplete = ..., cache: Incomplete = ...) -> Incomplete: ...
	# database.py:536. One field gives its value, a list of fields a tuple, as_dict a frappe._dict; None when no row
	# matches. A one-item list gives the bare value at run time: name a single field as a str.
	@overload
	def get_value(
		self,
		doctype: str,
		filters: Filters = ...,
		fieldname: str = ...,
		ignore: bool = ...,
		as_dict: Literal[False] = ...,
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
		as_dict: Literal[False] = ...,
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
		as_dict: Literal[True],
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
		as_dict: bool = ...,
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
		as_dict: Literal[True],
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
		as_dict: Literal[False] = ...,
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
		as_dict: Literal[False] = ...,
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
		as_dict: bool = ...,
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
	def get_values_from_single(self, fields: Incomplete, filters: Incomplete, doctype: Incomplete, as_dict: Incomplete = ..., debug: Incomplete = ..., update: Incomplete = ..., *, run: Incomplete = ..., pluck: Incomplete = ..., distinct: Incomplete = ...) -> Incomplete: ...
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
	def _get_update_dict(fieldname: str | dict, value: Any, *, modified: str, modified_by: str, update_modified: bool) -> dict[str, Any]: ...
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
	def get_singles_value(self, *args: Incomplete, **kwargs: Incomplete) -> Incomplete: ...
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
	def bulk_update(self, doctype: str, doc_updates: dict, *, chunk_size: int = ..., modified: str | None = ..., modified_by: str | None = ..., update_modified: bool = ..., debug: bool = ...) -> Incomplete: ...
	@staticmethod
	def _build_and_run_bulk_update_query(doctype: str, doc_updates: dict, modified_dict: dict | None = ..., debug: bool = ...) -> Incomplete: ...
	def set_global(self, key: Incomplete, val: Incomplete, user: Incomplete = ...) -> Incomplete: ...
	def get_global(self, key: Incomplete, user: Incomplete = ...) -> Incomplete: ...
	def get_default(self, key: Incomplete, parent: Incomplete = ...) -> Incomplete: ...
	@staticmethod
	def set_default(key: Incomplete, val: Incomplete, parent: Incomplete = ..., parenttype: Incomplete = ...) -> Incomplete: ...
	@staticmethod
	def add_default(key: Incomplete, val: Incomplete, parent: Incomplete = ..., parenttype: Incomplete = ...) -> Incomplete: ...
	@staticmethod
	def get_defaults(key: Incomplete = ..., parent: Incomplete = ...) -> Incomplete: ...
	def begin(self, *, read_only: Incomplete = ...) -> Incomplete: ...
	@contextmanager
	def read_only(self) -> _Generator[Incomplete]: ...
	def _set_session_read_only(self, read_only: bool) -> None: ...
	def commit(self, *, chain: bool = ...) -> None: ...
	def run_after_transaction_callbacks(self, callbacks: CallbackManager) -> Incomplete: ...
	def rollback(self, *, save_point: str | None = ..., chain: bool = ...) -> None: ...
	def savepoint(self, save_point: str) -> None: ...
	def release_savepoint(self, save_point: str) -> None: ...
	def field_exists(self, dt: Incomplete, fn: Incomplete) -> Incomplete: ...
	def table_exists(self, doctype: str, cached: bool = ...) -> bool: ...
	def has_table(self, doctype: Incomplete) -> Incomplete: ...
	def get_tables(self, cached: Incomplete = ...) -> Incomplete: ...
	def a_row_exists(self, doctype: Incomplete) -> Incomplete: ...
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
	def format_date(date: Incomplete) -> Incomplete: ...
	@staticmethod
	def format_datetime(datetime: Incomplete) -> Incomplete: ...
	def get_creation_count(self, doctype: Incomplete, minutes: Incomplete) -> Incomplete: ...
	def get_db_table_columns(self, table: Incomplete) -> list[str]: ...
	def get_table_columns(self, doctype: Incomplete) -> Incomplete: ...
	def has_column(self, doctype: Incomplete, column: Incomplete) -> Incomplete: ...
	def has_index(self, table_name: Incomplete, index_name: Incomplete) -> Incomplete: ...
	def add_index(self, doctype: Incomplete, fields: Incomplete, index_name: Incomplete = ...) -> Incomplete: ...
	def add_unique(self, doctype: Incomplete, fields: Incomplete, constraint_name: Incomplete = ...) -> Incomplete: ...
	@staticmethod
	def get_index_name(fields: Incomplete) -> Incomplete: ...
	def get_system_setting(self, key: Incomplete) -> Incomplete: ...
	def close(self) -> Incomplete: ...
	@staticmethod
	def escape(s: str, percent: bool = ...) -> str: ...
	is_column_missing: Incomplete
	def get_descendants(self, doctype: Incomplete, name: Incomplete) -> Incomplete: ...
	def is_missing_table_or_column(self, e: Incomplete) -> Incomplete: ...
	def multisql(self, sql_dict: Incomplete, values: Incomplete = ..., **kwargs: Incomplete) -> Incomplete: ...
	# database.py:1502. Runs DELETE with no document hooks.
	def delete(
		self, doctype: str, filters: Mapping[str, object] | Sequence[object] | None = ..., debug: bool = ..., **kwargs: object
	) -> object: ...
	def truncate(self, doctype: str) -> Incomplete: ...
	def drop_columns(self, doctype: str, columns: list[str]) -> Incomplete: ...
	def get_last_created(self, doctype: Incomplete) -> Incomplete: ...
	def log_touched_tables(self, query: Incomplete, query_type: Incomplete) -> Incomplete: ...
	def bulk_insert(self, doctype: str, fields: list[str], values: Iterable[Sequence[Any]], ignore_duplicates: Incomplete = ..., *, chunk_size: Incomplete = ...) -> Incomplete: ...
	def create_sequence_table(self) -> Incomplete: ...
	def create_sequence(self, *args: Incomplete, **kwargs: Incomplete) -> Incomplete: ...
	def set_next_sequence_val(self, *args: Incomplete, **kwargs: Incomplete) -> Incomplete: ...
	def get_next_sequence_val(self, *args: Incomplete, **kwargs: Incomplete) -> Incomplete: ...
	def get_row_size(self, doctype: str) -> int: ...
	def rename_column(self, doctype: str, old_column_name: str, new_column_name: str) -> Incomplete: ...
	@contextmanager
	def unbuffered_cursor(self) -> _Generator[Incomplete]: ...
	def get_routines(self) -> Incomplete: ...
	socket: Incomplete
	host: Incomplete
	port: Incomplete
	user: Incomplete
	password: Incomplete
	cur_db_name: Incomplete
	_conn: MySQLdbConnection | MariadbConnection | PostgresConnection | SQLiteConnection
	transaction_writes: Incomplete
	auto_commit_on_many_writes: Incomplete
	value_cache: Incomplete
	logger: Incomplete
	before_commit: CallbackManager
	after_commit: CallbackManager
	before_rollback: CallbackManager
	after_rollback: CallbackManager
	_disable_transaction_control: Incomplete
	in_read_only_transaction: Incomplete
	_cursor: MySQLdbCursor | MariadbCursor | PostgresCursor | SQLiteCursor
@contextmanager
def savepoint(catch: type | tuple[type, ...] = ...) -> _Generator[Incomplete]: ...
def get_query_execution_timeout() -> int: ...
def get_print_sql_flag() -> bool: ...
