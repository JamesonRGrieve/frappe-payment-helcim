# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/workflow/doctype/workflow_transition/workflow_transition.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class WorkflowTransition(Document):
	action: DF.Link
	allow_self_approval: DF.Check
	allowed: DF.Link
	condition: DF.Code | None
	next_state: DF.Link
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	send_email_to_creator: DF.Check
	state: DF.Link
	transition_tasks: DF.Link | None
	workflow_builder_id: DF.Data | None
