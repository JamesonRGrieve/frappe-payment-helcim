# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/stock/doctype/item_supplier/item_supplier.py
# (erpnext v16.62.0, GPL-3.0) by its AST: its auto-generated field types, and every method and function as the
# source annotates it (Incomplete where it does not). Other module-level names come through __getattr__.
from typing import Any, Literal

from _typeshed import Incomplete

from frappe.model.document import Document
from frappe.types import DF

class ItemSupplier(Document):
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	supplier: DF.Link
	supplier_part_no: DF.Data | None

def __getattr__(name: str) -> Incomplete: ...
