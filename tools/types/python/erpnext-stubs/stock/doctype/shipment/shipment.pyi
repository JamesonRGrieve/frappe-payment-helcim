# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub, drafted from erpnext/stock/doctype/shipment/shipment.py
# (erpnext v16.62.0, GPL-3.0) by its AST: its auto-generated field types, and every method and function as the
# source annotates it (Incomplete where it does not). Other module-level names come through __getattr__.
from typing import Any, Literal

from _typeshed import Incomplete

from erpnext.stock.doctype.shipment_delivery_note.shipment_delivery_note import ShipmentDeliveryNote
from erpnext.stock.doctype.shipment_parcel.shipment_parcel import ShipmentParcel
from frappe.model.document import Document
from frappe.types import DF

class Shipment(Document):
	amended_from: DF.Link | None
	awb_number: DF.Data | None
	carrier: DF.Data | None
	carrier_service: DF.Data | None
	delivery_address: DF.TextEditor | None
	delivery_address_name: DF.Link
	delivery_company: DF.Link | None
	delivery_contact: DF.TextEditor | None
	delivery_contact_email: DF.Data | None
	delivery_contact_name: DF.Link | None
	delivery_customer: DF.Link | None
	delivery_supplier: DF.Link | None
	delivery_to: DF.Data | None
	delivery_to_type: DF.Literal['Company', 'Customer', 'Supplier']
	description_of_content: DF.SmallText
	incoterm: DF.Link | None
	pallets: DF.Literal['No', 'Yes']
	parcel_template: DF.Link | None
	pickup: DF.Data | None
	pickup_address: DF.TextEditor | None
	pickup_address_name: DF.Link
	pickup_company: DF.Link | None
	pickup_contact: DF.TextEditor | None
	pickup_contact_email: DF.Data | None
	pickup_contact_name: DF.Link | None
	pickup_contact_person: DF.Link | None
	pickup_customer: DF.Link | None
	pickup_date: DF.Date
	pickup_from: DF.Time
	pickup_from_type: DF.Literal['Company', 'Customer', 'Supplier']
	pickup_supplier: DF.Link | None
	pickup_to: DF.Time
	pickup_type: DF.Literal['Pickup', 'Self delivery']
	service_provider: DF.Data | None
	shipment_amount: DF.Currency
	shipment_delivery_note: DF.Table[ShipmentDeliveryNote]
	shipment_id: DF.Data | None
	shipment_parcel: DF.Table[ShipmentParcel]
	shipment_type: DF.Literal['Goods', 'Documents']
	status: DF.Literal['Draft', 'Submitted', 'Booked', 'Cancelled', 'Completed']
	total_weight: DF.Float
	tracking_status: DF.Literal['', 'In Progress', 'Delivered', 'Returned', 'Lost']
	tracking_status_info: DF.Data | None
	tracking_url: DF.SmallText | None
	value_of_goods: DF.Currency
	def on_discard(self) -> Incomplete: ...
	def validate(self) -> Incomplete: ...
	def before_update_after_submit(self) -> Incomplete: ...
	def on_submit(self) -> Incomplete: ...
	def on_cancel(self) -> Incomplete: ...
	def validate_weight(self) -> Incomplete: ...
	def set_total_weight(self) -> Incomplete: ...
	def get_total_weight(self) -> Incomplete: ...
	def validate_pickup_time(self) -> Incomplete: ...
	def validate_parties(self) -> Incomplete: ...
	def has_party_details_changed(self, side: Incomplete) -> Incomplete: ...
	def validate_party_links(self, side: Incomplete, party_type: Incomplete, party: Incomplete) -> Incomplete: ...
	def validate_delivery_notes(self) -> Incomplete: ...
	def validate_delivery_note_row(self, row: Incomplete) -> Incomplete: ...
	def set_value_of_goods(self) -> Incomplete: ...

def is_linked_to_party(doctype: Incomplete, name: Incomplete, party_type: Incomplete, party: Incomplete) -> Incomplete: ...
def get_other_shipment(delivery_note: Incomplete, shipment_name: Incomplete, for_update: Incomplete = ...) -> Incomplete: ...
def get_address_name(ref_doctype: Incomplete, docname: Incomplete) -> Incomplete: ...
def get_contact_name(ref_doctype: Incomplete, docname: Incomplete) -> Incomplete: ...
def get_company_contact(user: str) -> Incomplete: ...
def __getattr__(name: str) -> Incomplete: ...
