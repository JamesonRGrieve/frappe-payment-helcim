# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pricing_rule/utils.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Mapping, MutableMapping, Sequence
from typing import TypeVar

from frappe.model.document import Document

_R = TypeVar("_R")

def validate_coupon_code(coupon_name: str, customer: str | None = ...) -> None: ...
# utils.py:827. A JSON list ("[...]") or a comma-separated string of rule names.
def get_applied_pricing_rules(pricing_rules: str | None) -> list[str]: ...
# utils.py:259. Appends to the SQL where-clause text and fills the values it names (the mapping is changed in place).
def get_other_conditions(conditions: str, values: MutableMapping[str, object], args: Mapping[str, object]) -> str: ...
# utils.py:423. Rules are the rows get_pricing_rules selects; those within the qty and amount range come back, unchanged.
def filter_pricing_rules_for_qty_amount(qty: float, rate: float, pricing_rules: Sequence[_R], args: Mapping[str, object] | None = ...) -> list[_R]: ...
# utils.py:105. Without a document every rule passes (the same sequence comes back).
def filter_pricing_rule_based_on_condition(pricing_rules: Sequence[_R], doc: Document | None = ...) -> Sequence[_R]: ...
