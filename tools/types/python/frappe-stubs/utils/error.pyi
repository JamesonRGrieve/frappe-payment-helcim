# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/error.py (frappe v16.62.2, MIT), drafted by AST and hand-typed. frappe.log_error is
# log_error (error.py:37): the title and message are text; a message left out logs the current traceback.
from frappe.core.doctype.error_log.error_log import ErrorLog

LDAP_BASE_EXCEPTION: str

def _is_ldap_exception(e: BaseException) -> bool: ...
def log_error(
	title: str | None = ...,
	message: str | None = ...,
	reference_doctype: str | None = ...,
	reference_name: str | int | None = ...,
	*,
	defer_insert: bool = ...,
) -> ErrorLog: ...
def get_error_fingerprint(exception: BaseException | None = ...) -> str | None: ...
def get_error_metadata() -> str: ...
def log_error_snapshot(exception: Exception) -> None: ...
def guess_exception_source(exception: str) -> str | None: ...
