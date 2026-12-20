# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/subscription/subscription.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.subscription_plan_detail.subscription_plan_detail import SubscriptionPlanDetail
from frappe.model.document import Document
from frappe.types import DF
class Subscription(Document):
	additional_discount_amount: DF.Currency
	additional_discount_percentage: DF.Percent
	apply_additional_discount: DF.Literal['', 'Grand Total', 'Net Total']
	cancel_at_period_end: DF.Check
	cancelation_date: DF.Date | None
	company: DF.Link | None
	cost_center: DF.Link | None
	current_invoice_end: DF.Date | None
	current_invoice_start: DF.Date | None
	days_until_due: DF.Int
	end_date: DF.Date | None
	follow_calendar_months: DF.Check
	generate_invoice_at: DF.Literal['End of the current subscription period', 'Beginning of the current subscription period', 'Days before the current subscription period']
	generate_new_invoices_past_due_date: DF.Check
	number_of_days: DF.Int
	party: DF.DynamicLink
	party_type: DF.Link
	plans: DF.Table[SubscriptionPlanDetail]
	purchase_tax_template: DF.Link | None
	sales_tax_template: DF.Link | None
	start_date: DF.Date | None
	status: DF.Literal['', 'Trialing', 'Active', 'Grace Period', 'Cancelled', 'Unpaid', 'Completed']
	submit_invoice: DF.Check
	trial_period_end: DF.Date | None
	trial_period_start: DF.Date | None
	def validate(self) -> None: ...
	# subscription.py:746. Stops invoices being generated (already created ones stay); throws InvoiceCancelled when it is cancelled.
	def cancel_subscription(self) -> None: ...
	def process(self, posting_date: DateTimeLikeObject | None = ...) -> bool: ...
	@staticmethod
	def is_paid(invoice: Document) -> bool: ...
type DateTimeLikeObject = str | date
