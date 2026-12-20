# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_invoice/test_pos_invoice.py (erpnext v16.62.0, GPL-3.0): the test helper
# the in-house apps import.
from erpnext.accounts.doctype.pos_invoice.pos_invoice import POSInvoice

# L.1601. Builds a POS Invoice from the keyword arguments (it makes a POS Profile when none is given) and returns it,
# saved.
def create_pos_invoice(**args: object) -> POSInvoice: ...
