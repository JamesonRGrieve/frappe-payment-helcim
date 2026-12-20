# SPDX-License-Identifier: AGPL-3.0-or-later
"""What the tests share beyond the Helcim replay: a Helcim Settings to test with, a page's context for a given
query, and a webhook call as Helcim would sign it."""

import base64
import hashlib
import hmac
from types import ModuleType
from typing import TYPE_CHECKING, cast
from unittest import TestCase

from werkzeug.test import EnvironBuilder
from werkzeug.wrappers import Request

import frappe

if TYPE_CHECKING:
	from werkzeug.datastructures import Headers

	from payment_helcim.payment_helcim.doctype.helcim_settings.helcim_settings import HelcimSettings


def ensure_settings(name: str, **fields: str) -> HelcimSettings:
	"""Helcim Settings ``name`` (made with ``fields`` the first time)."""
	if not frappe.db.exists("Helcim Settings", name):
		frappe.get_doc({"doctype": "Helcim Settings", "gateway_name": name, **fields}).insert()
	return cast("HelcimSettings", frappe.get_doc("Helcim Settings", name))


def page_context(test: TestCase, page: ModuleType, **form: str) -> frappe._dict[str, object]:
	"""``page.get_context`` for a request with query ``form``; the request's form, response and redirect are put
	back afterwards."""
	saved = frappe.local.form_dict, frappe.local.response, frappe.local.flags.redirect_location
	frappe.local.form_dict = frappe._dict(form)
	frappe.local.response = frappe._dict()
	frappe.local.flags.redirect_location = None

	def restore() -> None:
		frappe.local.form_dict, frappe.local.response, frappe.local.flags.redirect_location = saved

	test.addCleanup(restore)
	context: frappe._dict[str, object] = frappe._dict()
	page.get_context(context)
	return context


def signature(verifier_token: str, webhook_id: str, timestamp: str, raw: str) -> str:
	"""Helcim's webhook signature: base64(HMAC-SHA256(base64decode(verifier token), "id.timestamp.body"))."""
	key = base64.b64decode(verifier_token)
	digest = hmac.new(key, f"{webhook_id}.{timestamp}.{raw}".encode(), hashlib.sha256).digest()
	return base64.b64encode(digest).decode()


def webhook_request(test: TestCase, raw: str, verifier_token: str | None = None) -> None:
	"""Makes the current request Helcim's POST of ``raw``, signed with ``verifier_token``, or with a signature
	that matches nothing when that is None; the request is put back afterwards."""
	webhook_id, timestamp = "msg_2KWPBgLlAfxdpx2AI54pPJ85f4W", "1733763600"
	signed = "bm90LWEtc2lnbmF0dXJl"  # base64 of "not-a-signature"
	if verifier_token:
		signed = signature(verifier_token, webhook_id, timestamp, raw)
	headers = {
		"webhook-id": webhook_id,
		"webhook-timestamp": timestamp,
		"webhook-signature": f"v1,{signed}",
		"Content-Type": "application/json",
	}
	signed_headers: Headers = cast("Headers", headers)
	builder = EnvironBuilder(method="POST", data=raw, headers=signed_headers)
	request = Request(builder.get_environ())
	saved = getattr(frappe.local, "request", None)
	frappe.local.request = request
	test.addCleanup(setattr, frappe.local, "request", saved)
