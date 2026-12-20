# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/query_builder/utils.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.query_builder.builder import MariaDB
from frappe.query_builder.builder import Postgres
from frappe.query_builder.builder import SQLite
from pypika.queries import QueryBuilder
def get_query(*args: object, **kwargs: object) -> QueryBuilder: ...
def get_query_builder(type_of_db: str) -> Postgres | MariaDB | SQLite: ...
