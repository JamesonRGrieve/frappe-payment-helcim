# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/manufacturing/doctype/operation/operation.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.manufacturing.doctype.sub_operation.sub_operation import SubOperation
from frappe.model.document import Document
from frappe.types import DF
class Operation(Document):
	batch_size: DF.Int
	create_job_card_based_on_batch_size: DF.Check
	description: DF.Text | None
	is_corrective_operation: DF.Check
	quality_inspection_template: DF.Link | None
	sub_operations: DF.Table[SubOperation]
	total_operation_time: DF.Float
	workstation: DF.Link | None
	def validate(self) -> None: ...
