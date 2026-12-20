# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/stock/doctype/delivery_trip/delivery_trip.py
# (erpnext v16.62.0, GPL-3.0) by its AST: its auto-generated field types, and every method and function as the
# source annotates it. Other module-level names come through __getattr__.
from typing import Any, Literal

from frappe.database.database import Row
from frappe import _dict

from erpnext.stock.doctype.delivery_stop.delivery_stop import DeliveryStop
from frappe.model.document import Document
from frappe.types import DF

class DeliveryTrip(Document):
	amended_from: DF.Link | None
	company: DF.Link
	delivery_stops: DF.Table[DeliveryStop]
	departure_time: DF.Datetime
	driver: DF.Link | None
	driver_address: DF.Link | None
	driver_email: DF.Data | None
	driver_name: DF.Data | None
	email_notification_sent: DF.Check
	employee: DF.Link | None
	naming_series: DF.Data
	status: DF.Literal['Draft', 'Scheduled', 'In Transit', 'Completed', 'Cancelled']
	total_distance: DF.Float
	uom: DF.Link | None
	vehicle: DF.Link
	def __init__(self, *args: object, **kwargs: object) -> None: ...
	def validate(self) -> None: ...
	def on_update(self) -> None: ...
	def on_trash(self) -> None: ...
	def on_submit(self) -> None: ...
	def on_update_after_submit(self) -> None: ...
	def on_cancel(self) -> None: ...
	def update_status(self) -> None: ...

def get_default_contact(out: _dict[str, object], name: str) -> Row | None: ...
def get_default_address(out: _dict[str, object], name: str) -> Row | None: ...
def get_attachments(delivery_stop: DeliveryStop) -> list[dict[str, object]]: ...
def __getattr__(name: str) -> object: ...
