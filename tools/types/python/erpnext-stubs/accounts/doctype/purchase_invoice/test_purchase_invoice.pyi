# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, from erpnext/accounts/doctype/purchase_invoice/test_purchase_invoice.py (erpnext v16.62.0,
# GPL-3.0). Hand-typed: the make_purchase_invoice test helper; the rest of the module is left Incomplete.
from _typeshed import Incomplete

from erpnext.accounts.doctype.purchase_invoice.purchase_invoice import PurchaseInvoice

# test_purchase_invoice.py:5010. Builds a Purchase Invoice from keyword arguments (supplier, company, item_code, qty,
# rate, warehouse, update_stock, is_return, ...); inserts it unless do_not_save, then submits it unless
# do_not_submit. Returns it either way.
def make_purchase_invoice(**args: object) -> PurchaseInvoice: ...
def make_purchase_invoice_against_cost_center(**args: object) -> PurchaseInvoice: ...
def __getattr__(name: str) -> Incomplete: ...
