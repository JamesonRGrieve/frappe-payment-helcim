# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/loyalty_program/loyalty_program.py (erpnext v16.62.0, GPL-3.0): the function
# the in-house apps import.
from datetime import date

from frappe.types import _dict

# L.90. The customer's loyalty program details (get_loyalty_program_details, L.123) updated with the points
# (get_loyalty_details) and, from the collection rules, tier_name and collection_factor: a frappe._dict of those.
def get_loyalty_program_details_with_points(
	customer: str,
	loyalty_program: str | None = ...,
	expiry_date: str | date | None = ...,
	company: str | None = ...,
	silent: bool = ...,
	include_expired_entry: bool = ...,
	current_transaction_amount: float = ...,
) -> _dict[str, object]: ...
