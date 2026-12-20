# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/doctype/web_page_view/web_page_view.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class WebPageView(Document):
	browser: DF.Data | None
	browser_version: DF.Data | None
	campaign: DF.Data | None
	content: DF.Data | None
	is_unique: DF.Data | None
	medium: DF.Data | None
	path: DF.Data | None
	referrer: DF.Data | None
	source: DF.Data | None
	time_zone: DF.Data | None
	user_agent: DF.Data | None
	visitor_id: DF.Data | None
