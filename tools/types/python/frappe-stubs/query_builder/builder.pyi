# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/query_builder/builder.py (frappe v16.62.2, MIT): the members apps reach through frappe.qb.
# DocType forwards its arguments to pypika's Table (builder.py:51-54), so it takes Table's.
from pypika import MySQLQuery, Order, PostgreSQLQuery, SQLLiteQuery
from pypika.queries import Query, QueryBuilder, Schema, Selectable, Table
from pypika.terms import Field as _Field, Function

from frappe.database.query import Engine
from frappe.types import _dict

class Base:
	terms: _dict[str, object]
	desc: Order
	asc: Order
	Schema: type[Schema]
	Table: type[Table]
	engine: Engine
	@staticmethod
	def functions(name: str, *args: object, **kwargs: object) -> Function: ...
	@staticmethod
	def DocType(table_name: str, schema: Schema | str | None = ..., alias: str | None = ..., query_cls: type[Query] | None = ...) -> Table: ...
	@classmethod
	def into(cls, table: Table | str, *args: object, **kwargs: object) -> QueryBuilder: ...
	@classmethod
	def update(cls, table: Table | str, *args: object, **kwargs: object) -> QueryBuilder: ...

class MariaDB(Base, MySQLQuery):
	Field: type[_Field]
	@classmethod
	def from_(cls, table: Selectable | str, *args: object, **kwargs: object) -> QueryBuilder: ...

class Postgres(Base, PostgreSQLQuery):
	@classmethod
	def Field(cls, field_name: str, *args: object, **kwargs: object) -> _Field: ...
	@classmethod
	def from_(cls, table: Selectable | str, *args: object, **kwargs: object) -> QueryBuilder: ...

class SQLite(Base, SQLLiteQuery):
	Field: type[_Field]
	@classmethod
	def from_(cls, table: Selectable | str, *args: object, **kwargs: object) -> QueryBuilder: ...
