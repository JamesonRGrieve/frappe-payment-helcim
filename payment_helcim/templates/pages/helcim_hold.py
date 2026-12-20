# SPDX-License-Identifier: AGPL-3.0-or-later
"""Helcim hold page (``?request=<Integration Request>``, from ``HelcimSettings.get_hold_url``): a HelcimPay.js
preauthorisation for the request's own amount, which is read from the request, never the query."""

import frappe
from frappe import _
from frappe.utils import fmt_money
from payment_helcim import helcim_client, holds

no_cache = 1


def get_context(context: frappe._dict[str, object]) -> None:
	context.no_cache = 1
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = (
			f"/login?redirect-to=/helcim_hold?request={frappe.form_dict.request}"
		)
		raise frappe.Redirect
	log, data, _settings = holds.pending(frappe.form_dict.get("request") or "", frappe.session.user)
	context.request = log.name
	context.waiting = log.status == "Queued"
	context.title = data.get("title") or _("Authorise your card")
	context.description = data.get("description") or ""
	context.amount = fmt_money(data["amount"], currency=data["currency"])
	context.return_url = data["return_url"]
	context.pay_js_url = helcim_client.PAY_JS_URL
