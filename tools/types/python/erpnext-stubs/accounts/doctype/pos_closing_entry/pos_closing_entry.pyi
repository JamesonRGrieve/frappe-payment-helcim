# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_closing_entry/pos_closing_entry.py (erpnext v16.62.0, GPL-3.0): the class and the function the in-house apps use.
from erpnext.accounts.doctype.pos_opening_entry.pos_opening_entry import POSOpeningEntry
from erpnext.accounts.doctype.pos_closing_entry_detail.pos_closing_entry_detail import POSClosingEntryDetail
from erpnext.accounts.doctype.pos_closing_entry_taxes.pos_closing_entry_taxes import POSClosingEntryTaxes
from erpnext.accounts.doctype.pos_invoice_reference.pos_invoice_reference import POSInvoiceReference
from erpnext.accounts.doctype.sales_invoice_reference.sales_invoice_reference import SalesInvoiceReference
from erpnext.controllers.status_updater import StatusUpdater
from frappe.types import DF
class POSClosingEntry(StatusUpdater):
	amended_from: DF.Link | None
	company: DF.Link
	error_message: DF.SmallText | None
	grand_total: DF.Currency
	net_total: DF.Currency
	payment_reconciliation: DF.Table[POSClosingEntryDetail]
	period_end_date: DF.Datetime
	period_start_date: DF.Datetime
	pos_invoices: DF.Table[POSInvoiceReference]
	pos_opening_entry: DF.Link
	pos_profile: DF.Link
	posting_date: DF.Date
	posting_time: DF.Time
	sales_invoices: DF.Table[SalesInvoiceReference]
	status: DF.Literal['Draft', 'Submitted', 'Queued', 'Failed', 'Cancelled']
	taxes: DF.Table[POSClosingEntryTaxes]
	total_quantity: DF.Float
	total_taxes_and_charges: DF.Currency
	user: DF.Link
	def validate(self) -> None: ...
	def before_submit(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
	def retry(self) -> None: ...
# L.408. A new, unsaved closing entry for the opening entry's period, filled from its POS and sales invoices.
def make_closing_entry_from_opening(opening_entry: object) -> POSClosingEntry: ...
