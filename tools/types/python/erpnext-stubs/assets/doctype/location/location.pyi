# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/assets/doctype/location/location.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from frappe.types import DF
from frappe.utils.nestedset import NestedSet
class Location(NestedSet):
	area: DF.Float
	area_uom: DF.Link | None
	is_container: DF.Check
	is_group: DF.Check
	latitude: DF.Float
	lft: DF.Int
	location_name: DF.Data
	longitude: DF.Float
	old_parent: DF.Data | None
	parent_location: DF.Link | None
	rgt: DF.Int
	def validate(self) -> None: ...
