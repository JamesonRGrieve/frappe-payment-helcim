# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/controllers/item_variant.py (erpnext v16.62.0, GPL-3.0): the functions the in-house apps
# import.
from collections.abc import Mapping

from erpnext.stock.doctype.item.item import Item

# L.365. A new, unsaved variant of the template item for those attribute values (args maps attribute to value, or is
# its JSON); the attribute values it finds no use for are skipped.
def create_variant(item: str, args: Mapping[str, str] | str, use_template_image: bool | str = ...) -> Item: ...

# L.30. The existing variant with those attribute values, or with that manufacturer and part number; None when there
# is none (find_variant). A variant made from a manufacturer is created at once (make_variant_based_on_manufacturer).
def get_variant(
	template: str,
	args: Mapping[str, str] | str | None = ...,
	variant: str | None = ...,
	manufacturer: str | None = ...,
	manufacturer_part_no: str | None = ...,
) -> str | Item | None: ...
