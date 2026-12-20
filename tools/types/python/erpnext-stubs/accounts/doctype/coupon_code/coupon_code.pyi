# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/coupon_code/coupon_code.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.model.document import Document
from frappe.types import DF
class CouponCode(Document):
	amended_from: DF.Link | None
	coupon_code: DF.Data | None
	coupon_name: DF.Data
	coupon_type: DF.Literal['Promotional', 'Gift Card']
	customer: DF.Link | None
	description: DF.TextEditor | None
	from_external_ecomm_platform: DF.Check
	maximum_use: DF.Int
	pricing_rule: DF.Link | None
	used: DF.Int
	valid_from: DF.Date | None
	valid_upto: DF.Date | None
	def validate(self) -> None: ...
