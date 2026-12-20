# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from frappe/__init__.py (frappe v16.62.2, MIT) by its AST, then edited by hand.
# Hand-typed here: the request-local globals (db, session, flags, form_dict, request, local, cache), whitelist,
# has_permission, get_hooks, get_all and get_list (their dict rows are _dict[str, Any], so a row's fields read as
# attributes). Everything frappe/__init__.py re-exports comes from its own
# module, which is either stubbed beside this file (model/document, model/meta, utils/messages, ...) or read from
# frappe's source.
# (In a stub, `from m import x` without `as x` is private, so these add nothing to frappe's namespace.)
from collections.abc import Generator as _Generator
from collections.abc import Mapping, Sequence
from contextlib import contextmanager
from typing import Literal, ParamSpec, TypeVar, overload

from types import ModuleType

from frappe.database.database import Database, FieldValue, Filters, Row
from frappe.utils.redis_wrapper import ClientCache, RedisWrapper

# database/query.py:228 (fields: str | list | tuple | set | None). An entry is a field name, or a function call the query
# builder knows: {"COUNT": "*", "as": "n"}, {"SUM": "amount", "as": "total"} (FUNCTION_MAPPING, L.188-).
type _Fields = str | Sequence[str | Mapping[str, object]] | set[str] | None
_P = ParamSpec("_P")
_R = TypeVar("_R")

class _Session(_dict[str, Any]):
	"""frappe.session (frappe/sessions.py Session.get_session_data): the user, the session id and its data."""

	user: str
	sid: str
	data: _dict[str, Any]
import functools
import importlib
import inspect
import json
import os
import re
import sys
import threading
import warnings
from collections import defaultdict as defaultdict
from collections.abc import Callable as Callable, Iterable as Iterable
from typing import TYPE_CHECKING as TYPE_CHECKING, Any as Any, Optional as Optional, TypeAlias as TypeAlias, Union as Union
import orjson
# `import frappe` loads the utils package (frappe/__init__.py imports from it), so frappe.utils is an attribute.
from . import client as client, defaults as defaults, sessions as sessions, utils as utils
from werkzeug.datastructures import Headers as Headers
import frappe
from frappe.query_builder.utils import get_query as get_query, get_query_builder as get_query_builder
from frappe.utils.caching import deprecated_local_cache as local_cache
from frappe.utils.caching import request_cache as request_cache, site_cache as site_cache
from frappe.utils.data import as_unicode as as_unicode, bold as bold, cint as cint, cstr as cstr, safe_decode as safe_decode, safe_encode as safe_encode, sbool as sbool
from frappe.utils.local import Local as Local, LocalProxy as LocalProxy, release_local as release_local
from frappe.utils.translations import N_ as N_, _ as _, _lt as _lt, set_user_lang as set_user_lang
from .exceptions import *
# frappe._dict is Frappe's public API despite its underscore (as are _ and _lt above). basedpyright's
# reportPrivateUsage flags any use of such a name from another module, re-export or not, so the reference's
# pyproject turns that rule off (devtools README, pyproject settings).
from .types import _dict as _dict
from .utils.jinja import get_email_from_template as get_email_from_template, get_jenv as get_jenv, get_jloader as get_jloader, get_template as get_template, render_template as render_template
__version__: str
__title__: str
# frappe/__init__.py's TYPE_CHECKING imports: private here, as they are not attributes of frappe at run time.
from logging import Logger
from werkzeug.wrappers import Request
from frappe.model.document import Document
from frappe.query_builder.builder import MariaDB, Postgres
controllers: dict[str, type]
lazy_controllers: dict[str, type]
local: Local
# __init__.py:77 declares `RedisWrapper | None`; it is set before any app code runs (frappe.init / connect).
cache: RedisWrapper
client_cache: ClientCache
STANDARD_USERS: tuple[str, ...]
SITE_NAME_PATTERN: re.Pattern[str]
in_test: bool
type ConfType = _dict[str, Any]
type SessionType = _dict[str, Any]
type LogMessageType = _dict[str, Any]
type JobMetaType = _dict[str, Any]
type ResponseDict = _dict[str, Any]
type FlagsDict = _dict[str, Any]
type FormDict = _dict[str, str]
# __init__.py:105-140: the request-local proxies, as frappe's own TYPE_CHECKING block declares them; db is the
# Database base class (every backend inherits the methods apps call), session carries its known keys.
db: Database
qb: MariaDB | Postgres
conf: ConfType
form_dict: FormDict
form: FormDict
request: Request
job: JobMetaType
response: ResponseDict
session: _Session
user: str
flags: FlagsDict
error_log: list[dict[str, str]]
debug_log: list[str]
message_log: list[LogMessageType]
lang: str
def init(site: str, sites_path: str = ..., new_site: bool = ..., force: bool = ..., *, is_request: bool = ..., is_job: bool = ...) -> None: ...
def connect(site: str | None = ..., db_name: str | None = ..., set_admin_as_user: bool = ...) -> None: ...
def connect_replica() -> bool: ...
class init_site:
	def __init__(self, site: str | None = ...) -> None: ...
	def __enter__(self) -> Local: ...
	def __exit__(self, type: object, value: object, traceback: object) -> None: ...
	site: str
def destroy() -> None: ...
def errprint(msg: str) -> None: ...
def print_sql(enable: bool = ...) -> None: ...
def log(msg: str) -> None: ...
def set_user(username: str) -> None: ...
def get_user() -> object: ...
def get_roles(username: str | None = ...) -> list[str]: ...
def get_request_header(key: str, default: str | None = ...) -> str | None: ...
whitelisted: set[Callable[..., object]]
guest_methods: set[Callable[..., object]]
xss_safe_methods: set[Callable[..., object]]
allowed_http_methods_for_whitelisted_func: dict[Callable[..., object], list[str]]
# __init__.py:438. The decorated function keeps its own signature.
_Endpoint = TypeVar("_Endpoint", bound=Callable[..., object])

def whitelist(
	allow_guest: bool = ..., xss_safe: bool = ..., methods: list[str] | None = ...
) -> Callable[[_Endpoint], _Endpoint]: ...
def is_whitelisted(method: Callable[..., object]) -> None: ...
def read_only() -> Callable[[Callable[_P, _R]], Callable[_P, _R]]: ...
# __init__.py:554. Raises frappe.PermissionError unless the session user has one of the roles (any number of them:
# frappe's own `tuple[str]` annotation means a one-role tuple); a truthy message throws with the role list instead.
def only_for(roles: list[str] | tuple[str, ...] | str, message: bool = ...) -> None: ...
# __init__.py:606. throw=True raises frappe.PermissionError instead of returning False.
def has_permission(
	doctype: str | None = ...,
	ptype: str = ...,
	doc: Document | str | None = ...,
	user: str | None = ...,
	throw: bool = ...,
	*,
	parent_doctype: str | None = ...,
	debug: bool = ...,
	ignore_share_permissions: bool = ...,
) -> bool: ...
def has_website_permission(doc: Document | str | None = ..., ptype: str = ..., user: str | None = ..., verbose: bool = ..., doctype: str | None = ...) -> bool: ...
def is_table(doctype: str) -> bool: ...
def get_precision(doctype: str, fieldname: str, currency: str | None = ..., doc: 'Document' | None = ...) -> int: ...
def generate_hash(txt: str | None = ..., length: int = ...) -> str: ...
def set_value(doctype: str, docname: str | int, fieldname: str | Mapping[str, object], value: object = ...) -> object: ...
# __init__.py:741 → model/delete_doc.py: a name may be an autoincrement int, or a list of names (each is deleted).
# It returns False when the document is missing and ignore_missing is on, else None.
def delete_doc(doctype: str | None = ..., name: str | int | Sequence[str | int] | None = ..., force: bool = ..., ignore_doctypes: list[str] | None = ..., for_reload: bool = ..., ignore_permissions: bool = ..., flags: Mapping[str, object] | None = ..., ignore_on_trash: bool = ..., ignore_missing: bool = ..., delete_permanently: bool = ...) -> Literal[False] | None: ...
def reload_doctype(doctype: str, force: bool = ..., reset_permissions: bool = ...) -> None: ...
def reload_doc(module: str, dt: str | None = ..., dn: str | None = ..., force: bool = ..., reset_permissions: bool = ...) -> bool | list[bool]: ...
def rename_doc(doctype: str, old: str | int, new: str | int, force: bool = ..., merge: bool = ..., *, ignore_if_exists: bool = ..., show_alert: bool = ..., rebuild_search: bool = ...) -> str: ...
def get_module(modulename: str) -> ModuleType: ...
def scrub(txt: str) -> str: ...
def unscrub(txt: str) -> str: ...
def get_app_path(app_name: str, *joins: str) -> str: ...
def get_site_path(*joins: str) -> str: ...
def get_module_list(app_name: str) -> list[str]: ...
def get_installed_apps(*, _ensure_on_bench: bool = ...) -> list[str]: ...
def get_doc_hooks() -> dict[str, dict[str, object]]: ...
# __init__.py:994. A named hook is the apps' values merged: a list for a list or str hook, a dict for a dict hook
# (doc_events, override_doctype_class); iterating either gives str.
@overload
def get_hooks(hook: None = ..., default: object = ..., app_name: str | None = ...) -> _dict[str, object]: ...
@overload
def get_hooks(hook: str, default: object = ..., app_name: str | None = ...) -> list[str] | dict[str, object]: ...
@overload
def get_hooks(hook: str | None, default: object = ..., app_name: str | None = ...) -> _dict[str, object] | list[str] | dict[str, object]: ...
def setup_module_map(include_all_apps: bool = ...) -> None: ...
def get_file_json(path: str) -> object: ...
def read_file(path: str | bytes, raise_not_found: bool = ..., as_base64: bool = ...) -> str | None: ...
def get_attr(method_string: str) -> Any: ...
def call(fn: str | Callable[..., object], *args: object, **kwargs: object) -> object: ...
def _get_cached_signature_params(fn: Callable[..., object]) -> tuple[dict[str, Any], bool]: ...
def get_newargs(fn: Callable[..., object], kwargs: dict[str, Any]) -> dict[str, Any]: ...
def make_property_setter(args: Mapping[str, object], ignore_validate: bool = ..., validate_fields_for_doctype: bool = ..., is_system_generated: bool = ..., *, module: str | None = ...) -> None: ...
def respond_as_web_page(title: str, html: str, success: bool | None = ..., http_status_code: int | None = ..., context: dict[str, object] | None = ..., indicator_color: str | None = ..., primary_action: str = ..., primary_label: str | None = ..., fullpage: bool = ..., width: int | str | None = ..., template: str = ...) -> None: ...
def redirect(url: str) -> None: ...
def redirect_to_message(title: str, html: str, http_status_code: int | None = ..., context: dict[str, object] | None = ..., indicator_color: str | None = ...) -> str | None: ...
def build_match_conditions(doctype: str, as_condition: bool = ...) -> str | list[str]: ...
# __init__.py:1362 and 1385. pluck="name" gives names, another pluck that field's values, as_list tuples, otherwise
# frappe._dict rows. The second positional argument is `fields` (DatabaseQuery.execute), which Frappe swaps with the
# filters when it's given filters there: so filters by position beside `fields=` raise TypeError, as here.
@overload
def get_all(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: Literal["name"],
	as_list: Literal[False] = ...,
	run: Literal[True] = ...,
	filters: Filters = ...,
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
@overload
def get_all(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: str,
	as_list: Literal[False] = ...,
	run: Literal[True] = ...,
	filters: Filters = ...,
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
@overload
def get_all(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: None = ...,
	as_list: Literal[True],
	run: Literal[True] = ...,
	filters: Filters = ...,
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
@overload
def get_all(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: None = ...,
	as_list: Literal[False] = ...,
	run: Literal[True] = ...,
	filters: Filters = ...,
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
) -> list[_dict[str, Any]]: ...
@overload
def get_all(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: str | None = ...,
	as_list: bool = ...,
	run: bool = ...,
	filters: Filters = ...,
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
@overload
def get_list(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: Literal["name"],
	as_list: Literal[False] = ...,
	run: Literal[True] = ...,
	filters: Filters = ...,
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
@overload
def get_list(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: str,
	as_list: Literal[False] = ...,
	run: Literal[True] = ...,
	filters: Filters = ...,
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
@overload
def get_list(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: None = ...,
	as_list: Literal[True],
	run: Literal[True] = ...,
	filters: Filters = ...,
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
@overload
def get_list(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: None = ...,
	as_list: Literal[False] = ...,
	run: Literal[True] = ...,
	filters: Filters = ...,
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
) -> list[_dict[str, Any]]: ...
@overload
def get_list(
	doctype: str,
	fields: _Fields | Filters = ...,
	*,
	pluck: str | None = ...,
	as_list: bool = ...,
	run: bool = ...,
	filters: Filters = ...,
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
# __init__.py:1410 is `local.db.get_value(*args, **kwargs)`: the same overloads as Database.get_value.
@overload
def get_value(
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
# __init__.py:1425. Any mapping or sequence json can write, with json.dumps' own options.
def as_json(
	obj: Mapping[str, object] | Sequence[object],
	indent: int | None = ...,
	separators: tuple[str, str] | None = ...,
	ensure_ascii: bool = ...,
) -> str: ...
from frappe.deprecation_dumpster import frappe_get_test_records as get_test_records
def task(**task_kwargs: object) -> Callable[[Callable[_P, _R]], Callable[_P, _R]]: ...
loggers: dict[str, 'Logger']
log_level: int | None
def logger(module: str | None = ..., with_more_info: bool = ..., allow_site: str | bool = ..., filter: Callable[..., object] | None = ..., max_size: int = ..., file_count: int = ...) -> 'Logger': ...
def get_active_domains() -> list[str]: ...
def is_setup_complete() -> bool: ...
def validate_and_sanitize_search_inputs(fn: Callable[_P, _R]) -> Callable[_P, _R]: ...
def override_whitelisted_method(original_method: str) -> str: ...
from frappe.utils.messages import *
import frappe._optimizations
from frappe.cache_manager import clear_cache as clear_cache, reset_metadata_version as reset_metadata_version
from frappe.config import get_common_site_config as get_common_site_config, get_conf as get_conf, get_site_config as get_site_config
from frappe.core.doctype.system_settings.system_settings import get_system_settings as get_system_settings
from frappe.model.document import get_doc as get_doc, get_lazy_doc as get_lazy_doc, copy_doc as copy_doc, new_doc as new_doc, get_cached_doc as get_cached_doc, can_cache_doc as can_cache_doc, get_document_cache_key as get_document_cache_key, clear_document_cache as clear_document_cache, get_cached_value as get_cached_value, get_single_value as get_single_value, get_last_doc as get_last_doc, get_single as get_single, _set_document_in_cache as _set_document_in_cache
from frappe.model.meta import get_meta as get_meta
from frappe.realtime import publish_progress as publish_progress, publish_realtime as publish_realtime
from frappe.utils import get_traceback as get_traceback, mock as mock, parse_json as parse_json, safe_eval as safe_eval, create_folder as create_folder
from frappe.utils.background_jobs import enqueue as enqueue, enqueue_doc as enqueue_doc
from frappe.utils.error import log_error as log_error
from frappe.utils.formatters import format_value as format_value
from frappe.utils.print_utils import get_print as get_print, attach_print as attach_print
from frappe.email import sendmail as sendmail
from frappe.concurrency_limiter import concurrent_limit as concurrent_limit
format = format_value
delete_doc_if_exists = delete_doc
