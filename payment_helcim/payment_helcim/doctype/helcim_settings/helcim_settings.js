// SPDX-License-Identifier: AGPL-3.0-or-later
// The webhook URL is built on the server (a virtual field); these buttons copy it and run Helcim's connection test.
/** @typedef {FrappeDoc & { readonly webhook_url: string }} HelcimSettingsDoc */
frappe.ui.form.on(
	"Helcim Settings",
	/** @type {Record<string, FrappeFormEvent<HelcimSettingsDoc>>} */ ({
		refresh(frm) {
			if (frm.is_new()) return;
			frm.add_custom_button(__("Copy Webhook URL"), () => frappe.utils.copy_to_clipboard(frm.doc.webhook_url));
			frm.add_custom_button(__("Test Connection"), () =>
				frm.call({ method: "test_connection", doc: frm.doc, freeze: true }).then(() => frm.reload_doc())
			);
		},
	})
);
