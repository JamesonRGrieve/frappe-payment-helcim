# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/workflow/doctype/workflow_document_state/workflow_document_state.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class WorkflowDocumentState(Document):
	allow_edit: DF.Link
	avoid_status_override: DF.Check
	doc_status: DF.Literal['0', '1', '2']
	evaluate_as_expression: DF.Check
	is_optional_state: DF.Check
	message: DF.Text | None
	next_action_email_template: DF.Link | None
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	send_email: DF.Check
	state: DF.Link
	update_field: DF.Literal[None]
	update_value: DF.Data | None
	workflow_builder_id: DF.Data | None
