# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/workflow/doctype/workflow_action/workflow_action.py (frappe v16.62.2, MIT): the two functions
# the in-house apps import, with the parameters the source leaves unannotated read from its body.
from collections.abc import Mapping

from frappe.database.database import FieldValue
from frappe.model.document import Document
from frappe.types import _dict

# workflow_action.py:317. The Workflow Transitions out of that state (frappe.get_all rows with allowed, action, state,
# allow_self_approval, next_state, condition), minus the ones whose next state is optional or whose condition the
# document (doc may be None) does not satisfy.
def get_next_possible_transitions(
	workflow_name: str, state: str, doc: Document | Mapping[str, object] | None = ...
) -> list[_dict[str, FieldValue | None]]: ...

# workflow_action.py:478. The document's workflow-state field (a Link to Workflow State): doc.get(state field).
def get_doc_workflow_state(doc: Document | Mapping[str, object]) -> str | None: ...
