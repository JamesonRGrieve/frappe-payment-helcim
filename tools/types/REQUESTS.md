# Shared typing requests

The types every app shares live beside this file: `frappe.d.ts`, `erpnext-pos.d.ts` and `crm-form-script.d.ts` for
desk scripts, `python/` for Frappe, ERPNext, payments and the third-party libraries. An app never writes its own stub
for a shared call. When one is missing or wrong, add it to the reference (frappe-new-home-warranty, then
frappe-devtools) with the source file and line it was read from, and let the apps take it with `sync_app`.

Nothing is open. The requests gathered before December 2026 are all typed.

## Open rulings

- Frappe's TypeExporter writes the app's own child-table import above `from frappe.types import DF`, which fails ruff
  I001 whenever the app is first-party, and every doctype save rewrites it. Reorder it by hand for now. The candidate
  fix is per-app ruff isort config (`known-first-party`/`section-order`), to be tried here before it goes into the
  reference.
