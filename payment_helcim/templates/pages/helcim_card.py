# SPDX-License-Identifier: AGPL-3.0-or-later
"""Helcim card page (``?request=<Integration Request>&key=<secret>``, from ``HelcimSettings.get_card_url``): the
customer saves a card in Helcim's window, and it is not charged now."""

import frappe
from frappe import _
from payment_helcim import cards, helcim_client

no_cache = 1


def get_context(context: frappe._dict[str, object]) -> None:
	context.no_cache = 1
	key = str(frappe.form_dict.get("key") or "")
	log, data, _settings = cards.pending(str(frappe.form_dict.get("request") or ""), key)
	context.request = log.name
	context.key = key
	context.waiting = log.status == cards.QUEUED
	context.title = data["title"] or _("Save your card")
	context.description = data["description"]
	context.return_url = data["return_url"]
	context.pay_js_url = helcim_client.PAY_JS_URL
