# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_profile/pos_profile.py (erpnext v16, field types only from its doctype JSON).
from erpnext.accounts.doctype.pos_customer_group.pos_customer_group import POSCustomerGroup
from erpnext.accounts.doctype.pos_item_group.pos_item_group import POSItemGroup
from erpnext.accounts.doctype.pos_payment_method.pos_payment_method import POSPaymentMethod
from erpnext.accounts.doctype.pos_profile_user.pos_profile_user import POSProfileUser
from frappe.model.document import Document
from frappe.types import DF
class POSProfile(Document):
	disabled: DF.Check | None
	customer: DF.Link | None
	company: DF.Link
	country: DF.ReadOnly | None
	company_address: DF.Link | None
	applicable_for_users: DF.Table[POSProfileUser]
	payments: DF.Table[POSPaymentMethod]
	item_groups: DF.Table[POSItemGroup]
	customer_groups: DF.Table[POSCustomerGroup]
	letter_head: DF.Link | None
	tc_name: DF.Link | None
	select_print_heading: DF.Link | None
	selling_price_list: DF.Link | None
	currency: DF.Link
	write_off_account: DF.Link
	write_off_cost_center: DF.Link
	account_for_change_amount: DF.Link | None
	income_account: DF.Link | None
	expense_account: DF.Link | None
	cost_center: DF.Link | None
	taxes_and_charges: DF.Link | None
	apply_discount_on: DF.Literal['Grand Total', 'Net Total'] | None
	tax_category: DF.Link | None
	print_format: DF.Link | None
	warehouse: DF.Link
	ignore_pricing_rule: DF.Check | None
	update_stock: DF.Check | None
	hide_unavailable_items: DF.Check | None
	hide_images: DF.Check | None
	auto_add_item_to_cart: DF.Check | None
	allow_rate_change: DF.Check | None
	allow_discount_change: DF.Check | None
	validate_stock_on_save: DF.Check | None
	write_off_limit: DF.Currency
	disable_rounded_total: DF.Check | None
	utm_campaign: DF.Link | None
	utm_source: DF.Link | None
	utm_medium: DF.Link | None
	print_receipt_on_order_complete: DF.Check | None
	project: DF.Link | None
	set_grand_total_to_default_mop: DF.Check | None
	action_on_new_invoice: DF.Literal['Always Ask', 'Save Changes and Load New Invoice', 'Discard Changes and Load New Invoice'] | None
	allow_partial_payment: DF.Check | None
