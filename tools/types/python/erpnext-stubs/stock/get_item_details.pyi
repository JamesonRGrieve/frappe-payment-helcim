# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/get_item_details.py (erpnext v16.62.0, GPL-3.0): get_item_details. The source's
# ItemDetails and ItemDetailsCtx are both `frappe._dict`, bare there; a frappe._dict of str keys to anything here.
from collections.abc import Mapping

from frappe.model.document import Document
from frappe.types import _dict

type ItemDetails = _dict[str, object]
type ItemDetailsCtx = _dict[str, object]

# L.88.
def get_item_details(
	ctx: ItemDetailsCtx,
	doc: Document | str | Mapping[str, object] | None = ...,
	for_validate: bool | None = ...,
	overwrite_warehouse: bool = ...,
) -> ItemDetails: ...
