# SPDX-License-Identifier: AGPL-3.0-or-later
# Stub of pypika/queries.py (frappe's pypika fork at 7ef6e40, the commit frappe v16.62.2 pins; Apache-2.0), drafted
# by its AST with every function body dropped; the source's own annotations are kept as they are.
# Added: run and walk on QueryBuilder and _SetOperation. frappe sets them at import
# (frappe/query_builder/utils.py patch_query_execute: run is execute_query, which hands the built query to
# frappe.db.sql; walk is prepare_query). Without them, `.run()` resolved through Selectable.__getattr__ to a Field:
# "Object of type Field is not callable" (dropshipping, FDM 2026-12-16). run's overloads are frappe.db.sql's.
from typing import Literal, Self, overload

from frappe.database.database import FieldValue, Row
import sys
from collections.abc import Callable, Sequence, Set as AbstractSet
from copy import copy
from functools import reduce
from typing import TYPE_CHECKING, Any, Generic, TypeVar
from pypika.enums import Dialects, JoinType, ReferenceOption, SetOperation
from pypika.terms import ContainsCriterion, ArithmeticExpression, Criterion, EmptyCriterion, Field, Function, Index, Node, PeriodCriterion, Rollup, Star, Term, Tuple, ValueWrapper
from pypika.utils import JoinException, QueryException, RollupException, SetOperationException, builder, format_alias_sql, format_quotes, ignore_copy
__author__ = 'Timothy Heys'
__email__ = 'theys@kayak.com'
QB = TypeVar('QB', bound='QueryBuilder')

# Added: the Field that a table or query attribute gives. Its isin takes any list, tuple, set or frozenset of values
# (terms.py's annotation leaves them unparameterised, which reads as partly Unknown in dropshipping payment.py and routing.py).
class _TypedField(Field):
    def isin(self, arg: Sequence[object] | AbstractSet[object] | Term) -> ContainsCriterion:
        ...

class Selectable(Node):

    def __init__(self, alias: str) -> None:
        ...

    @builder
    def as_(self, alias: str) -> None:
        ...

    def field(self, name: str) -> _TypedField:
        ...

    @property
    def star(self) -> Star:
        ...

    @ignore_copy
    def __getattr__(self, name: str) -> _TypedField:
        ...

    @ignore_copy
    def __getitem__(self, name: str) -> _TypedField:
        ...

    def get_table_name(self) -> str:
        ...

class AliasedQuery(Selectable):

    def __init__(self, name: str, query: Selectable | None=None) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def __eq__(self, other: AliasedQuery) -> bool:
        ...

    def __hash__(self) -> int:
        ...

class Schema:

    def __init__(self, name: str, parent: Schema | None=None) -> None:
        ...

    def __eq__(self, other: Schema) -> bool:
        ...

    def __ne__(self, other: Schema) -> bool:
        ...

    @ignore_copy
    def __getattr__(self, item: str) -> Table:
        ...

    def get_sql(self, quote_char: str | None=None, **kwargs: Any) -> str:
        ...

class Database(Schema):

    @ignore_copy
    def __getattr__(self, item: str) -> Schema:
        ...

class Table(Selectable):

    @staticmethod
    def _init_schema(schema: str | list | tuple | Schema | None) -> str | list | tuple | Schema | None:
        ...

    def __init__(self, name: str, schema: Schema | str | None=None, alias: str | None=None, query_cls: type[Query] | None=None) -> None:
        ...

    def get_table_name(self) -> str:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    @builder
    def for_(self, temporal_criterion: Criterion) -> None:
        ...

    @builder
    def for_portion(self, period_criterion: PeriodCriterion) -> None:
        ...

    def __str__(self) -> str:
        ...

    def __eq__(self, other: object) -> bool:
        ...

    def __repr__(self) -> str:
        ...

    def __ne__(self, other: Any) -> bool:
        ...

    def __hash__(self) -> int:
        ...

    def select(self, *terms: int | float | str | bool | Term | Field) -> QueryBuilder:
        ...

    def update(self) -> QueryBuilder:
        ...

    def insert(self, *terms: int | float | str | bool | Term | Field) -> QueryBuilder:
        ...

def make_tables(*names: tuple[str, str] | str, **kwargs: Any) -> list[Table]:
    ...

class Column:

    def __init__(self, column_name: str, column_type: str | None=None, nullable: bool | None=None, default: Any | Term | None=None) -> None:
        ...

    def get_name_sql(self, **kwargs: Any) -> str:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def __str__(self) -> str:
        ...

def make_columns(*names: tuple[str, str] | str) -> list[Column]:
    ...

class PeriodFor:

    def __init__(self, name: str, start_column: str | Column, end_column: str | Column) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...
_TableClass = Table

class Query:

    @classmethod
    def _builder(cls, **kwargs: Any) -> QueryBuilder:
        ...

    @classmethod
    def from_(cls, table: Selectable | str, **kwargs: Any) -> QueryBuilder:
        ...

    @classmethod
    def create_table(cls, table: str | Table) -> CreateQueryBuilder:
        ...

    @classmethod
    def create_index(cls, index: str | Index) -> CreateIndexBuilder:
        ...

    @classmethod
    def drop_database(cls, database: Database | Table) -> DropQueryBuilder:
        ...

    @classmethod
    def drop_table(cls, table: str | Table) -> DropQueryBuilder:
        ...

    @classmethod
    def drop_user(cls, user: str) -> DropQueryBuilder:
        ...

    @classmethod
    def drop_view(cls, view: str) -> DropQueryBuilder:
        ...

    @classmethod
    def drop_index(cls, index: str | Index) -> DropQueryBuilder:
        ...

    @classmethod
    def into(cls, table: Table | str, **kwargs: Any) -> QueryBuilder:
        ...

    @classmethod
    def with_(cls, table: str | Selectable, name: str, **kwargs: Any) -> QueryBuilder:
        ...

    @classmethod
    def select(cls, *terms: int | float | str | bool | Term, **kwargs: Any) -> QueryBuilder:
        ...

    @classmethod
    def update(cls, table: str | Table, **kwargs: object) -> QueryBuilder:
        ...

    @classmethod
    def Table(cls, table_name: str, **kwargs: object) -> _TableClass:
        ...

    @classmethod
    def Tables(cls, *names: tuple[str, str] | str, **kwargs: Any) -> list[_TableClass]:
        ...

class _SetOperation(Selectable, Term):
    @overload
    def run(self, *, as_dict: Literal[True, 1], as_list: Literal[False, 0] = ..., debug: bool | int = ..., pluck: Literal[False] = ..., **kwargs: object) -> list[Row]: ...
    @overload
    def run(self, *, as_dict: Literal[False, 0] = ..., as_list: Literal[True, 1], debug: bool | int = ..., pluck: Literal[False] = ..., **kwargs: object) -> list[list[FieldValue | None]]: ...
    @overload
    def run(self, *, as_dict: Literal[False, 0] = ..., as_list: Literal[False, 0] = ..., debug: bool | int = ..., pluck: Literal[True], **kwargs: object) -> list[FieldValue | None]: ...
    @overload
    def run(self, *, as_dict: Literal[False, 0] = ..., as_list: Literal[False, 0] = ..., debug: bool | int = ..., pluck: Literal[False] = ..., **kwargs: object) -> tuple[tuple[FieldValue | None, ...], ...]: ...
    @overload
    def run(self, *, as_dict: bool | int = ..., as_list: bool | int = ..., debug: bool | int = ..., pluck: bool = ..., **kwargs: object) -> object: ...
    def walk(self) -> tuple[str, dict[str, object]]: ...

    def __init__(self, base_query: QueryBuilder, set_operation_query: QueryBuilder, set_operation: SetOperation, alias: str | None=None, wrapper_cls: type[ValueWrapper]=ValueWrapper) -> None:
        ...

    @builder
    def orderby(self, *fields: Field, **kwargs: Any) -> None:
        ...

    @builder
    def limit(self, limit: int) -> None:
        ...

    @builder
    def offset(self, offset: int) -> None:
        ...

    @builder
    def union(self, other: Selectable) -> None:
        ...

    @builder
    def union_all(self, other: Selectable) -> None:
        ...

    @builder
    def intersect(self, other: Selectable) -> None:
        ...

    @builder
    def except_of(self, other: Selectable) -> None:
        ...

    @builder
    def minus(self, other: Selectable) -> None:
        ...

    def __add__(self, other: Selectable) -> _SetOperation:
        ...

    def __mul__(self, other: Selectable) -> _SetOperation:
        ...

    def __sub__(self, other: QueryBuilder) -> _SetOperation:
        ...

    def __str__(self) -> str:
        ...

    def get_sql(self, with_alias: bool=False, subquery: bool=False, **kwargs: Any) -> str:
        ...

    def _orderby_sql(self, quote_char: str | None=None, **kwargs: Any) -> str:
        ...

    def _offset_sql(self) -> str:
        ...

    def _limit_sql(self) -> str:
        ...

class QueryBuilder(Selectable, Term):
    @overload
    def run(self, *, as_dict: Literal[True, 1], as_list: Literal[False, 0] = ..., debug: bool | int = ..., pluck: Literal[False] = ..., **kwargs: object) -> list[Row]: ...
    @overload
    def run(self, *, as_dict: Literal[False, 0] = ..., as_list: Literal[True, 1], debug: bool | int = ..., pluck: Literal[False] = ..., **kwargs: object) -> list[list[FieldValue | None]]: ...
    @overload
    def run(self, *, as_dict: Literal[False, 0] = ..., as_list: Literal[False, 0] = ..., debug: bool | int = ..., pluck: Literal[True], **kwargs: object) -> list[FieldValue | None]: ...
    @overload
    def run(self, *, as_dict: Literal[False, 0] = ..., as_list: Literal[False, 0] = ..., debug: bool | int = ..., pluck: Literal[False] = ..., **kwargs: object) -> tuple[tuple[FieldValue | None, ...], ...]: ...
    @overload
    def run(self, *, as_dict: bool | int = ..., as_list: bool | int = ..., debug: bool | int = ..., pluck: bool = ..., **kwargs: object) -> object: ...
    def walk(self) -> tuple[str, dict[str, object]]: ...
    QUOTE_CHAR = '"'
    SECONDARY_QUOTE_CHAR = "'"
    ALIAS_QUOTE_CHAR = None
    QUERY_ALIAS_QUOTE_CHAR = None
    QUERY_CLS = Query

    def __init__(self, dialect: Dialects | None=None, wrap_set_operation_queries: bool=True, wrapper_cls: type[ValueWrapper]=ValueWrapper, immutable: bool=True, as_keyword: bool=False) -> None:
        ...

    def __copy__(self) -> QueryBuilder:
        ...

    @builder
    def from_(self, selectable: Selectable | Query | str) -> None:
        ...

    @builder
    def replace_table(self, current_table: Table | None, new_table: Table | None) -> None:
        ...

    @builder
    def with_(self, selectable: Selectable, name: str) -> None:
        ...

    @builder
    def into(self, table: str | Table) -> None:
        ...

    @builder
    def select(self, *terms: Any) -> None:
        ...

    @builder
    def delete(self) -> None:
        ...

    @builder
    def update(self, table: str | Table) -> None:
        ...

    @builder
    def columns(self, *terms: Any) -> None:
        ...

    @builder
    def insert(self, *terms: Any) -> None:
        ...

    @builder
    def replace(self, *terms: Any) -> None:
        ...

    @builder
    def force_index(self, term: str | Index, *terms: str | Index) -> None:
        ...

    @builder
    def use_index(self, term: str | Index, *terms: str | Index) -> None:
        ...

    @builder
    def distinct(self) -> None:
        ...

    @builder
    def for_update(self) -> None:
        ...

    @builder
    def ignore(self) -> None:
        ...

    @builder
    def prewhere(self, criterion: Criterion) -> None:
        ...

    @builder
    def where(self, criterion: Term | EmptyCriterion) -> None:
        ...

    @builder
    def having(self, criterion: Term | EmptyCriterion) -> None:
        ...

    @builder
    def qualify(self, criterion: Term | EmptyCriterion) -> None:
        ...

    @builder
    def groupby(self, *terms: str | int | Term) -> None:
        ...

    @builder
    def with_totals(self) -> None:
        ...

    @builder
    def rollup(self, *terms: list | tuple | set | Term, **kwargs: Any) -> None:
        ...

    @builder
    def orderby(self, *fields: Any, **kwargs: Any) -> None:
        ...

    @builder
    def join(self, item: Table | QueryBuilder | AliasedQuery | Selectable, how: JoinType=JoinType.inner) -> Joiner[Self]:
        ...

    def inner_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def left_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def left_outer_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def right_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def right_outer_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def outer_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def full_outer_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def cross_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    def hash_join(self, item: Table | QueryBuilder | AliasedQuery) -> Joiner[Self]:
        ...

    @builder
    def limit(self, limit: int) -> None:
        ...

    @builder
    def offset(self, offset: int) -> None:
        ...

    @builder
    def union(self, other: QueryBuilder) -> _SetOperation:
        ...

    @builder
    def union_all(self, other: QueryBuilder) -> _SetOperation:
        ...

    @builder
    def intersect(self, other: QueryBuilder) -> _SetOperation:
        ...

    @builder
    def except_of(self, other: QueryBuilder) -> _SetOperation:
        ...

    @builder
    def minus(self, other: QueryBuilder) -> _SetOperation:
        ...

    @builder
    def set(self, field: Field | str, value: Any) -> None:
        ...

    def __add__(self, other: QueryBuilder) -> _SetOperation:
        ...

    def __mul__(self, other: QueryBuilder) -> _SetOperation:
        ...

    def __sub__(self, other: QueryBuilder) -> _SetOperation:
        ...

    @builder
    def slice(self, slice: slice) -> None:
        ...

    def __getitem__(self, item: Any) -> QueryBuilder | Field:
        ...

    @staticmethod
    def _list_aliases(field_set: Sequence[Field], quote_char: str | None=None) -> list[str]:
        ...

    def _select_field_str(self, term: str) -> None:
        ...

    def _select_field(self, term: Field) -> None:
        ...

    def _select_other(self, function: Function) -> None:
        ...

    def fields_(self) -> list[Field]:
        ...

    def do_join(self, join: Join) -> None:
        ...

    def is_joined(self, table: Table) -> bool:
        ...

    def _validate_table(self, term: Term) -> bool:
        ...

    def _tag_subquery(self, subquery: QueryBuilder) -> None:
        ...

    def _apply_terms(self, *terms: Any) -> None:
        ...

    def __str__(self) -> str:
        ...

    def __repr__(self) -> str:
        ...

    def __eq__(self, other: QueryBuilder) -> bool:
        ...

    def __ne__(self, other: QueryBuilder) -> bool:
        ...

    def __hash__(self) -> int:
        ...

    def _set_kwargs_defaults(self, kwargs: dict) -> None:
        ...

    def get_sql(self, with_alias: bool=False, subquery: bool=False, **kwargs: Any) -> str:
        ...

    def _apply_pagination(self, querystring: str, **kwargs: object) -> str:
        ...

    def _with_sql(self, **kwargs: Any) -> str:
        ...

    def _distinct_sql(self, **kwargs: Any) -> str:
        ...

    def _for_update_sql(self, **kwargs: object) -> str:
        ...

    def _select_sql(self, **kwargs: Any) -> str:
        ...

    def _insert_sql(self, **kwargs: Any) -> str:
        ...

    def _replace_sql(self, **kwargs: Any) -> str:
        ...

    @staticmethod
    def _delete_sql(**kwargs: Any) -> str:
        ...

    def _update_sql(self, **kwargs: Any) -> str:
        ...

    def _columns_sql(self, with_namespace: bool=False, **kwargs: Any) -> str:
        ...

    def _values_sql(self, **kwargs: Any) -> str:
        ...

    def _into_sql(self, **kwargs: Any) -> str:
        ...

    def _from_sql(self, with_namespace: bool=False, **kwargs: Any) -> str:
        ...

    def _using_sql(self, with_namespace: bool=False, **kwargs: Any) -> str:
        ...

    def _force_index_sql(self, **kwargs: Any) -> str:
        ...

    def _use_index_sql(self, **kwargs: Any) -> str:
        ...

    def _prewhere_sql(self, quote_char: str | None=None, **kwargs: Any) -> str:
        ...

    def _where_sql(self, quote_char: str | None=None, **kwargs: Any) -> str:
        ...

    def _group_sql(self, quote_char: str | None=None, alias_quote_char: str | None=None, groupby_alias: bool=True, **kwargs: Any) -> str:
        ...

    def _orderby_sql(self, quote_char: str | None=None, alias_quote_char: str | None=None, orderby_alias: bool=True, **kwargs: Any) -> str:
        ...

    def _rollup_sql(self) -> str:
        ...

    def _having_sql(self, quote_char: str | None=None, **kwargs: Any) -> str:
        ...

    def _qualify_sql(self, quote_char: str | None=None, **kwargs: Any) -> str:
        ...

    def _offset_sql(self) -> str:
        ...

    def _limit_sql(self) -> str:
        ...

    def _set_sql(self, **kwargs: Any) -> str:
        ...

    def pipe(self, func: Callable[..., object], *args: object, **kwargs: object) -> object:
        ...

class Joiner(Generic[QB]):

    def __init__(self, query: QB, item: Table | QueryBuilder | AliasedQuery, how: JoinType, type_label: str) -> None:
        ...

    def on(self, criterion: Criterion | None, collate: str | None=None) -> QB:
        ...

    def on_field(self, *fields: Any) -> QB:
        ...

    def using(self, *fields: Any) -> QB:
        ...

    def cross(self) -> QB:
        ...

class Join:

    def __init__(self, item: Term, how: JoinType) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def validate(self, _from: Sequence[Table], _joins: Sequence[Table]) -> None:
        ...

    @builder
    def replace_table(self, current_table: Table | None, new_table: Table | None) -> None:
        ...

class JoinOn(Join):

    def __init__(self, item: Term, how: JoinType, criteria: QueryBuilder, collate: str | None=None) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def validate(self, _from: Sequence[Table], _joins: Sequence[Table]) -> None:
        ...

    @builder
    def replace_table(self, current_table: Table | None, new_table: Table | None) -> None:
        ...

class JoinUsing(Join):

    def __init__(self, item: Term, how: JoinType, fields: Sequence[Field]) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def validate(self, _from: Sequence[Table], _joins: Sequence[Table]) -> None:
        ...

    @builder
    def replace_table(self, current_table: Table | None, new_table: Table | None) -> None:
        ...

class CreateQueryBuilder:
    QUOTE_CHAR = '"'
    SECONDARY_QUOTE_CHAR = "'"
    ALIAS_QUOTE_CHAR = None
    QUERY_CLS = Query

    def __init__(self, dialect: Dialects | None=None) -> None:
        ...

    def _set_kwargs_defaults(self, kwargs: dict) -> None:
        ...

    @builder
    def create_table(self, table: Table | str) -> None:
        ...

    @builder
    def temporary(self) -> None:
        ...

    @builder
    def unlogged(self) -> None:
        ...

    @builder
    def with_system_versioning(self) -> None:
        ...

    @builder
    def columns(self, *columns: str | tuple[str, str] | Column) -> None:
        ...

    @builder
    def period_for(self, name: str, start_column: str | Column, end_column: str | Column) -> None:
        ...

    @builder
    def unique(self, *columns: str | Column) -> None:
        ...

    @builder
    def primary_key(self, *columns: str | Column) -> None:
        ...

    @builder
    def foreign_key(self, columns: list[str | Column], reference_table: str | Table, reference_columns: list[str | Column], on_delete: ReferenceOption=None, on_update: ReferenceOption=None) -> None:
        ...

    @builder
    def as_select(self, query_builder: QueryBuilder) -> None:
        ...

    @builder
    def if_not_exists(self) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def _create_table_sql(self, **kwargs: Any) -> str:
        ...

    def _table_options_sql(self, **kwargs: object) -> str:
        ...

    def _column_clauses(self, **kwargs: object) -> list[str]:
        ...

    def _period_for_clauses(self, **kwargs) -> list[str]:
        ...

    def _unique_key_clauses(self, **kwargs) -> list[str]:
        ...

    def _primary_key_clause(self, **kwargs) -> str:
        ...

    def _foreign_key_clause(self, **kwargs) -> str:
        ...

    def _body_sql(self, **kwargs) -> str:
        ...

    def _as_select_sql(self, **kwargs: Any) -> str:
        ...

    def _prepare_columns_input(self, columns: list[str | Column]) -> list[Column]:
        ...

    def __str__(self) -> str:
        ...

    def __repr__(self) -> str:
        ...

class CreateIndexBuilder:

    def __init__(self) -> None:
        ...

    @builder
    def create_index(self, index: str | Index) -> None:
        ...

    @builder
    def columns(self, *columns: str | tuple[str, str] | Column) -> None:
        ...

    @builder
    def on(self, table: Table | str) -> None:
        ...

    @builder
    def where(self, criterion: Term | EmptyCriterion) -> None:
        ...

    @builder
    def unique(self) -> None:
        ...

    @builder
    def if_not_exists(self) -> None:
        ...

    def get_sql(self) -> str:
        ...

    def __str__(self) -> str:
        ...

    def __repr__(self) -> str:
        ...

class DropQueryBuilder:
    QUOTE_CHAR = '"'
    SECONDARY_QUOTE_CHAR = "'"
    ALIAS_QUOTE_CHAR = None
    QUERY_CLS = Query

    def __init__(self, dialect: Dialects | None=None) -> None:
        ...

    def _set_kwargs_defaults(self, kwargs: dict) -> None:
        ...

    @builder
    def drop_database(self, database: Database | str) -> None:
        ...

    @builder
    def drop_table(self, table: Table | str) -> None:
        ...

    @builder
    def drop_user(self, user: str) -> None:
        ...

    @builder
    def drop_view(self, view: str) -> None:
        ...

    @builder
    def drop_index(self, index: str) -> None:
        ...

    @builder
    def if_exists(self) -> None:
        ...

    def _set_target(self, kind: str, target: Database | Table | str) -> None:
        ...

    def get_sql(self, **kwargs: Any) -> str:
        ...

    def __str__(self) -> str:
        ...

    def __repr__(self) -> str:
        ...
