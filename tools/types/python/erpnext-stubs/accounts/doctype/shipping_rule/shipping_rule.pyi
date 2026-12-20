# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/shipping_rule/shipping_rule.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.shipping_rule_condition.shipping_rule_condition import ShippingRuleCondition
from erpnext.accounts.doctype.shipping_rule_country.shipping_rule_country import ShippingRuleCountry
from frappe.model.document import Document
from frappe.types import DF
class ShippingRule(Document):
	account: DF.Link
	calculate_based_on: DF.Literal['Fixed', 'Net Total', 'Net Weight']
	company: DF.Link
	conditions: DF.Table[ShippingRuleCondition]
	cost_center: DF.Link | None
	countries: DF.Table[ShippingRuleCountry]
	disabled: DF.Check
	label: DF.Data
	project: DF.Link | None
	shipping_amount: DF.Currency
	shipping_rule_type: DF.Literal['Selling', 'Buying']
	def validate(self) -> None: ...
	def apply(self, doc: Document) -> None: ...
	# shipping_rule.py:140. Throws when the document's shipping address has no country, or one the rule does not list.
	def validate_countries(self, doc: object) -> None: ...
	# shipping_rule.py:155. Adds or updates the shipping charge row in the document's taxes table.
	def add_shipping_rule_to_tax_table(self, doc: Document, shipping_amount: float) -> None: ...
