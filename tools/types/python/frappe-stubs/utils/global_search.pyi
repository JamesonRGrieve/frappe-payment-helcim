# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/utils/global_search.py (frappe v16.62.2, MIT): only the names the in-house apps use.
from frappe.model.document import Document

# global_search.py:244. Queues the document's in_global_search field values for the search index (nothing when search is disabled).
def update_global_search(doc: Document) -> None: ...

# global_search.py:373. Writes the queued values to the search index.
def sync_global_search() -> None: ...
