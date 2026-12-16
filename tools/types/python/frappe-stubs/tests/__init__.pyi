# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from frappe/tests/__init__.py (frappe v16.62.2, MIT), then edited by hand. Without it
# `from frappe.tests import IntegrationTestCase` was reportMissingTypeStubs (meta_messaging). The test case classes and
# context managers are re-exported from frappe/tests/classes, which is read from frappe's own (typed) source.
from frappe.deprecation_dumpster import (
	tests_get_system_setting as get_system_setting,
	tests_update_system_settings as update_system_settings,
)

from .classes import (
	IntegrationTestCase as IntegrationTestCase,
	MockedRequestTestCase as MockedRequestTestCase,
	UnitTestCase as UnitTestCase,
)
from .classes.context_managers import (
	change_settings as change_settings,
	debug_on as debug_on,
	enable_safe_exec as enable_safe_exec,
	freeze_time as freeze_time,
	patch_hooks as patch_hooks,
	set_user as set_user,
	switch_site as switch_site,
	timeout as timeout,
	timeout_context as timeout_context,
	trace_fields as trace_fields,
)

__all__ = [
	"IntegrationTestCase",
	"MockedRequestTestCase",
	"UnitTestCase",
	"change_settings",
	"debug_on",
	"enable_safe_exec",
	"freeze_time",
	"get_system_setting",
	"global_test_dependencies",
	"patch_hooks",
	"set_user",
	"switch_site",
	"timeout",
	"timeout_context",
	"trace_fields",
	"update_system_settings",
]

global_test_dependencies: list[str]
