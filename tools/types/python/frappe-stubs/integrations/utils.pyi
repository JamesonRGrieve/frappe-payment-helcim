# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/integrations/utils.py (frappe v16.62.2, MIT): create_request_log, the one name the in-house
# apps import. The source leaves its parameters unannotated; types here are read from the body.
from collections.abc import Mapping, Sequence

from frappe.integrations.doctype.integration_request.integration_request import IntegrationRequest

# utils.py:164. data is JSON text or a mapping (a str is json.loads-ed to read reference_doctype and
# reference_docname, L.185-190); data, error, request_headers and output are stored as JSON text (get_json, L.215:
# a str as it is, anything else through frappe.as_json). Every other keyword is a field of the Integration Request.
# Inserts it (ignoring permissions), commits, and returns it.
def create_request_log(
	data: str | Mapping[str, object],
	integration_type: str | None = ...,
	service_name: str | None = ...,
	name: str | None = ...,
	error: str | Mapping[str, object] | Sequence[object] | None = ...,
	request_headers: str | Mapping[str, object] | Sequence[object] | None = ...,
	output: str | Mapping[str, object] | Sequence[object] | None = ...,
	**kwargs: object,
) -> IntegrationRequest: ...
