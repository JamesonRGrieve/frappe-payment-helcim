# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/stock/doctype/batch/batch.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.types import _dict
from frappe.model.document import Document
from frappe.types import DF
from frappe.utils.data import DateTimeLikeObject
import datetime
class Batch(Document):
	allow_negative_stock_for_batch: DF.Check
	batch_id: DF.Data
	batch_qty: DF.Float
	description: DF.SmallText | None
	disabled: DF.Check
	expiry_date: DF.Date | None
	image: DF.AttachImage | None
	item: DF.Link
	item_name: DF.Data | None
	manufacturing_date: DF.Date | None
	parent_batch: DF.Link | None
	produced_qty: DF.Float
	qty_to_produce: DF.Float
	reference_doctype: DF.Link | None
	reference_name: DF.DynamicLink | None
	stock_uom: DF.Link | None
	supplier: DF.Link | None
	use_batchwise_valuation: DF.Check
	def validate(self) -> None: ...

# L.267. With a batch and a warehouse the batch's quantity there (a sum, serial_and_batch_bundle.py:3688-3689);
# otherwise the available batches as frappe._dict rows (batch_no, warehouse, qty, ...), those whose warehouse the user
# may read when no warehouse was given (L.311-322).
def get_batch_qty(
	batch_no: str | None = ...,
	warehouse: str | None = ...,
	item_code: str | None = ...,
	creation: DateTimeLikeObject | None = ...,
	posting_datetime: DateTimeLikeObject | None = ...,
	posting_date: DateTimeLikeObject | None = ...,
	posting_time: str | datetime.timedelta | None = ...,
	ignore_voucher_nos: list[str] | None = ...,
	for_stock_levels: bool = ...,
	consider_negative_batches: bool = ...,
	do_not_check_future_batches: bool = ...,
	ignore_reserved_stock: bool = ...,
) -> float | list[_dict[str, object]]: ...
