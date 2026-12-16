# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, from erpnext/accounts/doctype/sales_invoice_payment/sales_invoice_payment.py (erpnext v16.62.0,
# GPL-3.0): its auto-generated field types. The row of a Sales Invoice's or POS Invoice's payments table.
from frappe.model.document import Document
from frappe.types import DF

class SalesInvoicePayment(Document):
	account: DF.Link | None
	amount: DF.Currency
	base_amount: DF.Currency
	clearance_date: DF.Date | None
	default: DF.Check
	mode_of_payment: DF.Link
	parent: DF.Data
	parentfield: DF.Data
	parenttype: DF.Data
	reference_no: DF.Data | None
	type: DF.ReadOnly | None
