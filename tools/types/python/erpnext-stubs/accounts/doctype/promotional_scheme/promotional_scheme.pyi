# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/promotional_scheme/promotional_scheme.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.accounts.doctype.campaign_item.campaign_item import CampaignItem
from erpnext.accounts.doctype.customer_group_item.customer_group_item import CustomerGroupItem
from erpnext.accounts.doctype.customer_item.customer_item import CustomerItem
from erpnext.accounts.doctype.pricing_rule_brand.pricing_rule_brand import PricingRuleBrand
from erpnext.accounts.doctype.pricing_rule_item_code.pricing_rule_item_code import PricingRuleItemCode
from erpnext.accounts.doctype.pricing_rule_item_group.pricing_rule_item_group import PricingRuleItemGroup
from erpnext.accounts.doctype.promotional_scheme_price_discount.promotional_scheme_price_discount import PromotionalSchemePriceDiscount
from erpnext.accounts.doctype.promotional_scheme_product_discount.promotional_scheme_product_discount import PromotionalSchemeProductDiscount
from erpnext.accounts.doctype.sales_partner_item.sales_partner_item import SalesPartnerItem
from erpnext.accounts.doctype.supplier_group_item.supplier_group_item import SupplierGroupItem
from erpnext.accounts.doctype.supplier_item.supplier_item import SupplierItem
from erpnext.accounts.doctype.territory_item.territory_item import TerritoryItem
from frappe.model.document import Document
from frappe.types import DF
class PromotionalScheme(Document):
	applicable_for: DF.Literal['', 'Customer', 'Customer Group', 'Territory', 'Sales Partner', 'Campaign', 'Supplier', 'Supplier Group']
	apply_on: DF.Literal['', 'Item Code', 'Item Group', 'Brand', 'Transaction']
	apply_rule_on_other: DF.Literal['', 'Item Code', 'Item Group', 'Brand']
	brands: DF.Table[PricingRuleBrand]
	buying: DF.Check
	campaign: DF.TableMultiSelect[CampaignItem]
	company: DF.Link
	currency: DF.Link | None
	customer: DF.TableMultiSelect[CustomerItem]
	customer_group: DF.TableMultiSelect[CustomerGroupItem]
	disable: DF.Check
	is_cumulative: DF.Check
	item_groups: DF.Table[PricingRuleItemGroup]
	items: DF.Table[PricingRuleItemCode]
	mixed_conditions: DF.Check
	other_brand: DF.Link | None
	other_item_code: DF.Link | None
	other_item_group: DF.Link | None
	price_discount_slabs: DF.Table[PromotionalSchemePriceDiscount]
	product_discount_slabs: DF.Table[PromotionalSchemeProductDiscount]
	sales_partner: DF.TableMultiSelect[SalesPartnerItem]
	selling: DF.Check
	supplier: DF.TableMultiSelect[SupplierItem]
	supplier_group: DF.TableMultiSelect[SupplierGroupItem]
	territory: DF.TableMultiSelect[TerritoryItem]
	valid_from: DF.Date | None
	valid_upto: DF.Date | None
	def validate(self) -> None: ...
