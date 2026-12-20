# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of erpnext/assets/doctype/asset/asset.py (erpnext v16.62.0, GPL-3.0): only the names the in-house apps use, with the source's own annotations where it has them.
from frappe.model.document import Document
from frappe.types import DF
class Asset(Document):
	additional_asset_cost: DF.Currency
	amended_from: DF.Link | None
	asset_category: DF.Link | None
	asset_name: DF.Data
	asset_owner: DF.Literal["", "Company", "Supplier", "Customer"]
	asset_owner_company: DF.Link | None
	asset_quantity: DF.Int
	asset_type: DF.Literal["", "Existing Asset", "Composite Asset", "Composite Component"]
	available_for_use_date: DF.Date | None
	booked_fixed_asset: DF.Check
	calculate_depreciation: DF.Check
	company: DF.Link
	comprehensive_insurance: DF.Data | None
	cost_center: DF.Link | None
	custodian: DF.Link | None
	customer: DF.Link | None
	default_finance_book: DF.Link | None
	department: DF.Link | None
	depr_entry_posting_status: DF.Literal["", "Successful", "Failed"]
	depreciation_method: DF.Literal["", "Straight Line", "Double Declining Balance", "Written Down Value", "Manual" ]
	disposal_date: DF.Date | None
	finance_books: DF.Table[Document]
	frequency_of_depreciation: DF.Int
	image: DF.AttachImage | None
	insurance_end_date: DF.Date | None
	insurance_start_date: DF.Date | None
	insured_value: DF.Data | None
	insurer: DF.Data | None
	is_fully_depreciated: DF.Check
	item_code: DF.Link
	item_name: DF.ReadOnly | None
	journal_entry_for_scrap: DF.Link | None
	location: DF.Link
	maintenance_required: DF.Check
	naming_series: DF.Literal["ACC-ASS-.YYYY.-"]
	net_purchase_amount: DF.Currency
	next_depreciation_date: DF.Date | None
	opening_accumulated_depreciation: DF.Currency
	opening_number_of_booked_depreciations: DF.Int
	policy_number: DF.Data | None
	purchase_amount: DF.Currency
	purchase_date: DF.Date
	purchase_invoice: DF.Link | None
	purchase_invoice_item: DF.Data | None
	purchase_receipt: DF.Link | None
	purchase_receipt_item: DF.Data | None
	split_from: DF.Link | None
	status: DF.Literal["Draft", "Submitted", "Cancelled", "Partially Depreciated", "Fully Depreciated", "Sold", "Scrapped", "In Maintenance", "Out of Order", "Issue", "Receipt", "Capitalized", "Work In Progress"]
	supplier: DF.Link | None
	total_asset_cost: DF.Currency
	total_number_of_depreciations: DF.Int
	value_adjustment_amount: DF.Currency
	value_after_depreciation: DF.Currency
