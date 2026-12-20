# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/setup/doctype/sales_partner/sales_partner.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.setup.doctype.target_detail.target_detail import TargetDetail
from frappe.types import DF
from frappe.website.website_generator import WebsiteGenerator
class SalesPartner(WebsiteGenerator):
	commission_rate: DF.Float
	description: DF.TextEditor | None
	introduction: DF.Text | None
	logo: DF.Attach | None
	partner_name: DF.Data
	partner_type: DF.Link | None
	partner_website: DF.Data | None
	referral_code: DF.Data | None
	route: DF.Data | None
	show_in_website: DF.Check
	targets: DF.Table[TargetDetail]
	territory: DF.Link
	def validate(self) -> None: ...
