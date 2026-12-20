# SPDX-License-Identifier: AGPL-3.0-or-later
from frappe.model.document import Document


class HelcimTerminal(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		device: DF.Data
		mode_of_payment: DF.Link
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		pos_profile: DF.Link | None
		terminal_name: DF.Data
	# end: auto-generated types
