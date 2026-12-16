# Shared typing requests (open)

Frappe app owners send Frappe Development Manager the calls they need typed instead of writing their own stubs
(RC-grade order, 2026-12-14). Desk-JS items land in `frappe.d.ts` here first; Python items go into the shared
Frappe stubs, which don't exist yet. Delete an item once it's typed in the reference.

## Desk JS (frappe.d.ts)

Done through 2d94cb1: credit/pawn, scope_of_work, crm_heat_tracking.

Open, from Frappe Inventory (inventory_tracking):
- `new frappe.ui.Scanner({dialog, multiple, on_scan({decodedText})})`
- `frappe.pages[name].on_page_load(wrapper)`; `frappe.ui.make_app_page({parent, title, single_column})` returning a
  page with `add_field(df)` (field: `$wrapper`, get_value/set_value) and `main`
- `frappe.set_route(...parts)`, `frappe.get_route()`, `frappe.router.slug(dt)`, `frappe.router.on("change", fn)`
- `frappe.model.with_doctype/get_new_doc/add_child/set_value(cdt, cdn, field, value)/clear_doc`
- `frappe.db.get_value(dt, name, field)`, `frappe.db.get_list(dt, {filters, fields, limit})`
- `frappe.defaults.get_user_default(key)`, `frappe.datetime.now_datetime()`, `frappe.provide(ns)`
- `frappe.treeview_settings[dt].onload(treeview)` with `treeview.page.add_inner_button`; `cur_frm`
- FrappeCallOptions `silent`; FrappeForm `script_manager.trigger`, `set_df_property`, `add_child`, `dirty()`
- list view: `onload(listview)`, `listview.page.add_inner_button`, `add_action_item`, `get_checked_items()`,
  `listview.doctype`; Dialog `set_value`
- jQuery `toggle`, `toggleClass`, `parent`, `prepend`, `length`, `ready`; `$(document)`, `$(element)`

Open, from ERPNext Dealer Finance (floorplan, parts_counter; signatures from v16.62.2):
- FrappeForm `call<T>(method, args)`, `set_currency_labels(fields, currency, parentfield?)`, `set_df_property`
- `frappe.meta.get_docfield(dt, field)` returning a docfield with a writable `formatter`;
  `frappe.form.formatters.Currency(value, df, options?, doc?)`
- FrappeQueryReport `formatter(value, row, column, data, default_formatter)`, named FrappeReportFormatter
- listview_settings `formatters`; globals `flt(value, precision?)` and `format_number(value, format, decimals?)`

Open, from Frappe Partout and Frappe Bookings:
- `frm.dashboard.set_headline_alert(html, colour)`, `frm.print_doc()`
- `frappe.set_route(...parts: (string | Record<string, FrappeValue>)[])`; FrappePromptField `label` optional,
  `description` added
- `frappe.ui.form.on(doctype, fieldname, handler)` (the 3-argument form); JQuery `addClass`
- `frappe.views.calendar[dt] = {field_map, filters, get_events_method}`

Open, from Frappe Telephony and CRM Expansion (CRM form scripts, crm-form-script.d.ts):
- `__`, `call(method, args)`, `formDialog({title, fields, defaults, submitLabel})`, `toast.success`, and
  `this.doc` and `this.actions` (`{label, onClick}`)

## Python (shared Frappe stubs, not started)

Sent by: Dropshipping, Telephony, MDM, Licensing, Bookings, Dealer Finance, Last Video Store, CRM Expansion, NetBox,
Work Evidence and Referrals. Common to all of them:
- `frappe.get_doc` / `get_cached_doc` / `get_single` / `new_doc`, returning the doctype's controller class
  (overloads keyed by doctype where possible)
- `frappe.get_all` / `get_list`: `pluck=` gives `list[str]`, `fields=` gives `list[_dict]`, `as_list=` gives tuples
- `frappe.db.get_value`: one field gives a scalar or None, a list gives a tuple, `as_dict=True` gives `_dict | None`.
  Also `exists`, `count`, `set_value`, `get_single_value`, `set_single_value`, `get_singles_dict`, `delete`,
  `sql(as_dict=)`, `savepoint`, `rollback(save_point=)`, `escape` and `after_commit.add`
- `frappe.throw -> NoReturn`, `_`, `_dict` (Referrals asks for its generic spelling), `whitelist` keeping the
  signature, `enqueue`, `log_error`, `sendmail`, `has_permission`, `get_meta` (Meta: `has_field`, `get_field`,
  `fields`, `get_dashboard_data`), `get_hooks`, `cache` (`get_value`/`set_value`/`lock` context manager),
  `session`, `local`, `request`, `form_dict` and `flags`
- `frappe.utils` date and number helpers (`flt`, `cint`, `getdate`, `add_days`, `add_months`, `now_datetime`,
  `fmt_money`, `get_url` and others)
- Document: `get`, `set`, `append` (returns the child class), `insert`/`save`/`submit`/`cancel`, `db_set`,
  `get_doc_before_save`, `is_new`, `flags`, `check_permission`, `add_comment`, `get_password`,
  `set_onload`/`get_onload` and `has_value_changed`
- ERPNext helpers: `get_party_account`, `get_payment_entry`, `get_exchange_rate`, `make_*` mappers and
  `ERPNextTestSuite`
- Work Evidence: `types-boto3[s3]` is approved as a dev-only typing pin for the quality venv (not added yet)

## Open rulings

- Frappe Auction: frappe's TypeExporter writes the app's own child-table import above
  `from frappe.types import DF`, which fails ruff I001 whenever the app is first-party, and every doctype save
  rewrites it. Owners hand-reorder for now. The candidate fix is per-app ruff isort config
  (`known-first-party`/`section-order`), to be tried in nhw before it goes into the reference.
