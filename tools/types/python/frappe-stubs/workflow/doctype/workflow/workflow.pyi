# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/workflow/doctype/workflow/workflow.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
from frappe.workflow.doctype.workflow_document_state.workflow_document_state import WorkflowDocumentState
from frappe.workflow.doctype.workflow_transition.workflow_transition import WorkflowTransition
class Workflow(Document):
	document_type: DF.Link
	enable_action_confirmation: DF.Check
	is_active: DF.Check
	override_status: DF.Check
	send_email_alert: DF.Check
	states: DF.Table[WorkflowDocumentState]
	transitions: DF.Table[WorkflowTransition]
	workflow_data: DF.JSON | None
	workflow_name: DF.Data
	workflow_state_field: DF.Data
	def validate(self) -> None: ...
