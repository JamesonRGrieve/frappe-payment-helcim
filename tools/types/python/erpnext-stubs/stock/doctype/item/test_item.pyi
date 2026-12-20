# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/item/test_item.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Iterable
from collections.abc import Mapping
from erpnext.stock.doctype.item.item import Item
def make_item(item_code: str | None = ..., properties: Mapping[str, object] | None = ..., uoms: Iterable[Mapping[str, object]] | None = ..., barcode: str | None = ...) -> Item: ...
