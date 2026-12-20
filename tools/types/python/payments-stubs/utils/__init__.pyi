# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of payments/utils/__init__.py (the payments app the CI environment installs, GPL-3.0): the one name the in-house apps import. It
# re-exports payments/utils/utils.py:14.
from frappe.model.document import Document

# The gateway's settings document: the Payment Gateway's gateway_controller doctype when it names one, else
# "<gateway> Settings". A settings document that does not exist is thrown (frappe.throw), not returned.
def get_payment_gateway_controller(payment_gateway: str) -> Document: ...
