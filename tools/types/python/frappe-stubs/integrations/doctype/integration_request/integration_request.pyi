# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/integrations/doctype/integration_request/integration_request.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class IntegrationRequest(Document):
	data: DF.Code | None
	error: DF.Code | None
	integration_request_service: DF.Data | None
	is_remote_request: DF.Check
	output: DF.Code | None
	reference_docname: DF.DynamicLink | None
	reference_doctype: DF.Link | None
	request_description: DF.Data | None
	request_headers: DF.Code | None
	request_id: DF.Data | None
	response_headers: DF.Code | None
	status: DF.Literal['', 'Queued', 'Authorized', 'Completed', 'Cancelled', 'Failed']
	url: DF.SmallText | None
