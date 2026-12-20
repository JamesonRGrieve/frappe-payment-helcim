# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/payment_request/payment_request.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from typing import Literal, overload
from erpnext.accounts.doctype.payment_entry.payment_entry import PaymentEntry
from frappe.types import _dict
from erpnext.accounts.doctype.payment_reference.payment_reference import PaymentReference
from erpnext.accounts.doctype.subscription_plan_detail.subscription_plan_detail import SubscriptionPlanDetail
from frappe.model.document import Document
from frappe.types import DF
class PaymentRequest(Document):
	account: DF.ReadOnly | None
	amended_from: DF.Link | None
	bank: DF.Link | None
	bank_account: DF.Link | None
	bank_account_no: DF.ReadOnly | None
	branch_code: DF.ReadOnly | None
	company: DF.Link | None
	cost_center: DF.Link | None
	currency: DF.Link | None
	email_to: DF.Data | None
	failed_reason: DF.Data | None
	grand_total: DF.Currency
	iban: DF.ReadOnly | None
	is_a_subscription: DF.Check
	make_sales_invoice: DF.Check
	message: DF.Text | None
	mode_of_payment: DF.Link | None
	mute_email: DF.Check
	naming_series: DF.Data
	outstanding_amount: DF.Currency
	party: DF.DynamicLink | None
	party_account_currency: DF.Link | None
	party_name: DF.Data | None
	party_type: DF.Link | None
	payment_account: DF.ReadOnly | None
	payment_channel: DF.Literal['', 'Email', 'Phone', 'Other']
	payment_gateway: DF.ReadOnly | None
	payment_gateway_account: DF.Link | None
	payment_order: DF.Link | None
	payment_reference: DF.Table[PaymentReference]
	payment_request_type: DF.Literal['Outward', 'Inward']
	payment_url: DF.Data | None
	phone_number: DF.Data | None
	print_format: DF.Literal[None]
	project: DF.Link | None
	reference_doctype: DF.Link | None
	reference_name: DF.DynamicLink | None
	status: DF.Literal['', 'Draft', 'Requested', 'Initiated', 'Partially Paid', 'Payment Ordered', 'Paid', 'Failed', 'Cancelled']
	subject: DF.Data | None
	subscription_plans: DF.Table[SubscriptionPlanDetail]
	swift_number: DF.ReadOnly | None
	transaction_date: DF.Date | None
	def validate(self) -> None: ...
	def validate_currency(self) -> None: ...
	def before_submit(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
	# L.418. The gateway controller's get_payment_url(...): every gateway in the payments app returns the checkout URL.
	def get_payment_url(self) -> str: ...
	# L.454. The Payment Entry it creates, or None for a Phone payment channel (the request is only marked Paid).
	def set_as_paid(self) -> PaymentEntry | None: ...
	# L.466. The Payment Entry, inserted and submitted when submit is true.
	def create_payment_entry(self, submit: bool = ...) -> PaymentEntry: ...

# L.702. With return_doc the Payment Request itself (L.919-920), otherwise its as_dict() (L.922). Every keyword is a
# field of the request or a flag of the call (dt, dn, submit_doc, order_type, ...).
@overload
def make_payment_request(*, return_doc: Literal[True, 1], **args: object) -> PaymentRequest: ...
@overload
def make_payment_request(*, return_doc: Literal[False, 0, None] = ..., **args: object) -> _dict[str, object]: ...
@overload
def make_payment_request(*, return_doc: object, **args: object) -> PaymentRequest | _dict[str, object]: ...
