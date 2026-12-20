# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/utilities/transaction_base.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use.
from erpnext.controllers.status_updater import StatusUpdater

class TransactionBase(StatusUpdater):
	# transaction_base.py:27. Runs after an insert or save (not after db_set) and copies terms-and-conditions attachments.
	def on_change(self) -> None: ...
