# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/support/doctype/support_settings/support_settings.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.support.doctype.support_search_source.support_search_source import SupportSearchSource
from frappe.model.document import Document
from frappe.types import DF
class SupportSettings(Document):
	allow_resetting_service_level_agreement: DF.Check
	close_issue_after_days: DF.Int
	forum_url: DF.Data | None
	get_latest_query: DF.Data | None
	get_started_sections: DF.Code | None
	greeting_subtitle: DF.Data | None
	greeting_title: DF.Data | None
	post_description_key: DF.Data | None
	post_route_key: DF.Data | None
	post_route_string: DF.Data | None
	post_title_key: DF.Data | None
	response_key_list: DF.Data | None
	search_apis: DF.Table[SupportSearchSource]
	show_latest_forum_posts: DF.Check
	track_service_level_agreement: DF.Check
