# SPDX-License-Identifier: AGPL-3.0-or-later
"""The check behind each doctype's own test_<doctype>.py: the controller's auto-generated TYPE_CHECKING block names
every field the doctype's meta stores, with the matching DF type, and nothing else. A JSON edited without
regenerating the block fails here rather than leaving the type checker reading a stale schema. A virtual field the
controller implements as a property stays out of the block (the property is its type). No tests here: a test file
imports the module (`from payment_helcim.tests import schema`), so the base class itself is never collected.
Shape from frappe-retainer's tests/schema.py."""

from __future__ import annotations

import ast
import inspect

import frappe
from frappe.model import no_value_fields, table_fields
from frappe.model.base_document import get_controller
from frappe.tests import IntegrationTestCase

PARENT_FIELDS = ("parent", "parentfield", "parenttype")


def declared(doctype: str) -> dict[str, str]:
	"""Field name → annotation text, from the TYPE_CHECKING block of the doctype's controller class."""
	(cls,) = ast.parse(inspect.getsource(get_controller(doctype))).body
	assert isinstance(cls, ast.ClassDef)
	(block,) = (
		node
		for node in cls.body
		if isinstance(node, ast.If) and isinstance(node.test, ast.Name) and node.test.id == "TYPE_CHECKING"
	)
	return {
		node.target.id: ast.unparse(node.annotation)
		for node in block.body
		if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
	}


def is_property(doctype: str, fieldname: str) -> bool:
	return isinstance(inspect.getattr_static(get_controller(doctype), fieldname, None), property)


def expected(doctype: str) -> dict[str, str]:
	"""Field name → the DF type name its annotation must start with, from the doctype's meta."""
	meta = frappe.get_meta(doctype)
	fields = {
		field.fieldname: "Literal" if field.fieldtype == "Select" else field.fieldtype.replace(" ", "")
		for field in meta.fields
		if (field.fieldtype not in no_value_fields or field.fieldtype in table_fields)
		and not (field.is_virtual and is_property(doctype, field.fieldname))
	}
	if meta.istable:
		fields.update(dict.fromkeys(PARENT_FIELDS, "Data"))
	return fields


class SchemaCase(IntegrationTestCase):
	"""Subclassed by each doctype's test file with its DOCTYPE set."""

	DOCTYPE = ""

	def test_type_block_matches_meta(self) -> None:
		hints = declared(self.DOCTYPE)
		wanted = expected(self.DOCTYPE)
		self.assertEqual(sorted(hints), sorted(wanted))
		for fieldname, fieldtype in wanted.items():
			self.assertTrue(
				hints[fieldname].startswith(f"DF.{fieldtype}"),
				f"{self.DOCTYPE}.{fieldname}: {hints[fieldname]} is not DF.{fieldtype}",
			)
