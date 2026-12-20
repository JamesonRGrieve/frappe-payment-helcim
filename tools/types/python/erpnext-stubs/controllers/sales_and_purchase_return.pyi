# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/controllers/sales_and_purchase_return.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from collections.abc import Mapping
from frappe.model.document import Document
# sales_and_purchase_return.py:821. The return (credit or debit note, delivery or receipt return) mapped from the source: a new
# unsaved document with is_return set, or target_doc filled in.
def make_return_doc(doctype: str, source_name: str, target_doc: str | Mapping[str, object] | Document | None = ..., return_against_rejected_qty: bool = ...) -> Document: ...
