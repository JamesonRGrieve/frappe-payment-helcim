# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/model/workflow.py (frappe v16.62.2, MIT): the names the in-house apps use, with the
# parameters the source leaves unannotated read from its body.
from collections.abc import Mapping

import frappe
from frappe.model.document import Document

# workflow.py:23-33.
class WorkflowStateError(frappe.ValidationError): ...
class WorkflowTransitionError(frappe.ValidationError): ...
class WorkflowPermissionError(frappe.ValidationError): ...

# workflow.py:35. The name of the active Workflow on that doctype: the cached name, else the lookup's (a Link value),
# None when the doctype has no active Workflow.
def get_workflow_name(doctype: str) -> str | None: ...

# workflow.py:311 (get_cached_value of the Workflow's workflow_state_field, a Data field).
def get_workflow_state_field(workflow_name: str) -> str | None: ...

# workflow.py:120. Runs the transition and returns the saved document (run_workflow_transition, L.125).
def apply_workflow(doc: Document | str | Mapping[str, object], action: str) -> Document: ...
