# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/manufacturing/doctype/workstation/workstation.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations.
from erpnext.manufacturing.doctype.workstation_cost.workstation_cost import WorkstationCost
from erpnext.manufacturing.doctype.workstation_working_hour.workstation_working_hour import WorkstationWorkingHour
from frappe.model.document import Document
from frappe.types import DF
class Workstation(Document):
	description: DF.Text | None
	disabled: DF.Check
	holiday_list: DF.Link | None
	hour_rate: DF.Currency
	off_status_image: DF.AttachImage | None
	on_status_image: DF.AttachImage | None
	plant_floor: DF.Link | None
	production_capacity: DF.Int
	status: DF.Literal['Production', 'Off', 'Idle', 'Problem', 'Maintenance', 'Setup']
	total_working_hours: DF.Float
	warehouse: DF.Link | None
	working_hours: DF.Table[WorkstationWorkingHour]
	workstation_costs: DF.Table[WorkstationCost]
	workstation_name: DF.Data
	workstation_type: DF.Link | None
	def validate(self) -> None: ...
