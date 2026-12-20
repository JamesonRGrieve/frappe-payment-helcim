# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/subscription_plan/subscription_plan.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from datetime import date
from frappe.model.document import Document
from frappe.types import DF
class SubscriptionPlan(Document):
	billing_interval: DF.Literal['Day', 'Week', 'Month', 'Year']
	billing_interval_count: DF.Int
	cost: DF.Currency
	cost_center: DF.Link | None
	currency: DF.Link
	item: DF.Link
	payment_gateway: DF.Link | None
	plan_name: DF.Data
	price_determination: DF.Literal['', 'Fixed Rate', 'Based On Price List', 'Monthly Rate']
	price_list: DF.Link | None
	product_price_id: DF.Data | None
	def validate(self) -> None: ...
# subscription_plan.py:45. The price for the plan: Fixed Rate, Based On Price List or Monthly Rate (the only three choices the field holds).
def get_plan_rate(plan: str, quantity: float = ..., customer: str | None = ..., start_date: str | date | None = ..., end_date: str | date | None = ..., prorate_factor: float = ..., party: str | None = ...) -> float: ...
