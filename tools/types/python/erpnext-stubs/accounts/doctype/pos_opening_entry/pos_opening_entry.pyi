# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/accounts/doctype/pos_opening_entry/pos_opening_entry.py (erpnext v16, field types only from its doctype JSON).
from erpnext.accounts.doctype.pos_opening_entry_detail.pos_opening_entry_detail import POSOpeningEntryDetail
from erpnext.controllers.status_updater import StatusUpdater
from frappe.types import DF
class POSOpeningEntry(StatusUpdater):
	period_start_date: DF.Datetime
	period_end_date: DF.Date | None
	posting_date: DF.Date
	company: DF.Link
	pos_profile: DF.Link
	user: DF.Link
	amended_from: DF.Link | None
	set_posting_date: DF.Check | None
	status: DF.Literal['Draft', 'Open', 'Closed', 'Cancelled'] | None
	pos_closing_entry: DF.Data | None
	balance_details: DF.Table[POSOpeningEntryDetail]
