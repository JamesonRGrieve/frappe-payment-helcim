# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks a JSON value against an OpenAPI 3 / Swagger 2 schema (ported from wp-woo-idempotent-importer's
tools/OpenApiValidator.php by way of frappe-idempotent-importer's and frappe-payment-square's tools/openapi.py;
here a response is looked up by its status, falling back to the operation's ``default``). No undeclared
property may appear (a fixture can't invent a field) unless the schema allows extra keys
(``additionalProperties``). With ``complete_objects`` every declared property must be present (sources that
return complete objects); otherwise only the schema's ``required`` ones, and an optional property may be null
(Swagger 2 has no ``nullable``). Supports type (a
name, or OpenAPI 3.1's list of names, ``null`` included), nullable / x-nullable, enum, minimum, maximum,
items, properties, required, additionalProperties, allOf, $ref, and oneOf/anyOf (a value must match at
least one member; overlapping members aren't rejected)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import cast

NULL_TYPE = "null"
OPENAPI_REF_PREFIX = "#/components/schemas/"
SWAGGER_REF_PREFIX = "#/definitions/"
MIN_UNION_MEMBERS = 2  # a one-member oneOf/anyOf is a $ref in disguise, validated as that member
TEMPLATE_PARAMETER = re.compile(r"\\\{[A-Za-z_]+\\\}")

type Schema = dict[str, object]


class OpenApiValidator:
	def __init__(self, schemas: dict[str, Schema], ref_prefix: str, complete_objects: bool) -> None:
		self._schemas = schemas
		self._ref_prefix = ref_prefix
		self._complete = complete_objects

	def validate(self, value: object, schema: Schema, path: str = "$", optional: bool = False) -> list[str]:
		"""Every violation, each with its JSON path."""
		schema = self._resolve(schema)
		members = self._members(schema)
		if value is None:
			nullable = self._is_nullable(schema) or (optional and not self._complete)
			return [] if nullable else [f"{path} is null but not nullable"]
		if members is not None:
			return self._any_member(value, members, path)
		types = types_of(schema)
		if types and not any(has_type(value, kind) for kind in types):
			return [f"{path} should be {' or '.join(types)}, got {type(value).__name__}"]
		errors: list[str] = []
		enum = schema.get("enum")
		if isinstance(enum, list):
			enum_items = cast("list[object]", enum)
			if not any(same(value, allowed) for allowed in enum_items):
				errors.append(f"{path} is not one of {', '.join(json.dumps(item) for item in enum_items)}")
		if isinstance(value, str):
			min_length, max_length = schema.get("minLength"), schema.get("maxLength")
			if isinstance(min_length, int) and len(value) < min_length:
				errors.append(f"{path} is shorter than {min_length}")
			if isinstance(max_length, int) and len(value) > max_length:
				errors.append(f"{path} is longer than {max_length}")
		number = isinstance(value, int | float) and not isinstance(value, bool)
		minimum, maximum = schema.get("minimum"), schema.get("maximum")
		if number and isinstance(minimum, int | float) and cast("float", value) < minimum:
			errors.append(f"{path} is below {minimum}")
		if number and isinstance(maximum, int | float) and cast("float", value) > maximum:
			errors.append(f"{path} is above {maximum}")
		if isinstance(value, list) and isinstance(schema.get("items"), dict):
			for index, item in enumerate(cast("list[object]", value)):
				errors += self.validate(item, cast("Schema", schema["items"]), f"{path}[{index}]")
		if ("properties" in schema or "additionalProperties" in schema) and (
			isinstance(value, dict) or value == []
		):
			# PHP-backed APIs send an empty object as [].
			errors += self._object(
				cast("dict[str, object]", value) if isinstance(value, dict) else {}, schema, path
			)
		return errors

	def _object(self, value: dict[str, object], schema: Schema, path: str) -> list[str]:
		properties = cast("dict[str, Schema]", schema.get("properties") or {})
		listed = schema.get("required")
		required: list[str] = (
			[name for name in cast("list[object]", listed) if isinstance(name, str)]
			if isinstance(listed, list)
			else []
		)
		errors: list[str] = []
		for name, property_schema in properties.items():
			is_required = self._complete or name in required
			if name not in value:
				if is_required:
					errors.append(f"{path}.{name} is missing")
				continue
			errors += self.validate(value[name], property_schema, f"{path}.{name}", not is_required)
		extra = schema.get("additionalProperties", False)
		for name, item in value.items():
			if name in properties:
				continue
			if isinstance(extra, dict):
				errors += self.validate(item, cast("Schema", extra), f"{path}.{name}")
			elif extra is not True:
				errors.append(f"{path}.{name} is not in the spec")
		return errors

	def _resolve(self, schema: Schema) -> Schema:
		"""Follows $ref and single-member oneOf/anyOf, merges allOf members, keeping the wrapper's nullable."""
		nullable = declares_null(schema)
		while True:
			one = schema.get("oneOf") if isinstance(schema.get("oneOf"), list) else schema.get("anyOf")
			ref = schema.get("$ref")
			if isinstance(ref, str) and ref.startswith(self._ref_prefix):
				name = ref.removeprefix(self._ref_prefix)
				if name not in self._schemas:
					raise LookupError(f"Unknown schema {ref}")
				schema = self._schemas[name]
			elif isinstance(one, list) and len(cast("list[object]", one)) == 1:
				schema = cast("Schema", cast("list[object]", one)[0])
			elif isinstance(schema.get("allOf"), list):
				schema = self._merge(schema)
			else:
				return {**schema, "nullable": True} if nullable else schema
			nullable = nullable or declares_null(schema)

	def _merge(self, schema: Schema) -> Schema:
		"""One schema from an allOf: the members' properties and required lists combined."""
		members = cast("list[Schema]", schema["allOf"])
		merged: Schema = {key: value for key, value in schema.items() if key != "allOf"}
		properties: dict[str, Schema] = dict(cast("dict[str, Schema]", merged.get("properties") or {}))
		required: list[str] = list(cast("list[str]", merged.get("required") or []))
		for member in members:
			resolved = self._resolve(member)
			properties |= cast("dict[str, Schema]", resolved.get("properties") or {})
			required += [
				name for name in cast("list[str]", resolved.get("required") or []) if name not in required
			]
			if merged.get("type") is None and resolved.get("type") is not None:
				merged["type"] = resolved["type"]
			if "additionalProperties" in resolved and "additionalProperties" not in merged:
				merged["additionalProperties"] = resolved["additionalProperties"]
		return {**merged, "properties": properties, "required": required}

	def _any_member(self, value: object, members: list[Schema], path: str) -> list[str]:
		rejections: list[str] = []
		for member in members:
			errors = self.validate(value, member, path)
			if not errors:
				return []
			rejections.append(errors[0])
		return [f"{path} matches no oneOf/anyOf member ({' | '.join(rejections)})"]

	@staticmethod
	def _members(schema: Schema) -> list[Schema] | None:
		members = schema.get("oneOf") if isinstance(schema.get("oneOf"), list) else schema.get("anyOf")
		if not isinstance(members, list) or len(cast("list[object]", members)) < MIN_UNION_MEMBERS:
			return None
		return cast("list[Schema]", members)

	def _is_nullable(self, schema: Schema) -> bool:
		if declares_null(schema):
			return True
		return any(self._is_nullable(self._resolve(member)) for member in self._members(schema) or [])


def types_of(schema: Schema) -> list[str]:
	kind = schema.get("type")
	if isinstance(kind, str):
		return [kind]
	return (
		[item for item in cast("list[object]", kind) if isinstance(item, str)]
		if isinstance(kind, list)
		else []
	)


def declares_null(schema: Schema) -> bool:
	return schema.get("nullable") is True or schema.get("x-nullable") is True or NULL_TYPE in types_of(schema)


def has_type(value: object, kind: str) -> bool:
	match kind:
		case "null":
			return value is None
		case "object":
			return isinstance(value, dict) or value == []
		case "array":
			return isinstance(value, list)
		case "string":
			return isinstance(value, str)
		case "integer":
			return isinstance(value, int) and not isinstance(value, bool)
		case "number":
			return isinstance(value, int | float) and not isinstance(value, bool)
		case "boolean":
			return isinstance(value, bool)
		case _:
			return True


def same(value: object, allowed: object) -> bool:
	"""Equality as PHP's strict ``in_array`` sees it (a boolean is not a number)."""
	return type(value) is type(allowed) and value == allowed


@dataclass(frozen=True)
class ApiSpec:
	"""One published API document (OpenAPI 3 or Swagger 2): its schemas, and the 200 response schema of an
	operation on a concrete request path. A request path is matched after stripping the document's server
	prefix (e.g. ``/rest/[^/]+``), given as a regular expression."""

	schemas: dict[str, Schema]
	ref_prefix: str
	paths: dict[str, object]
	prefix_pattern: str

	@classmethod
	def of(cls, document: dict[str, object], prefix_pattern: str) -> ApiSpec:
		swagger = "swagger" in document
		schemas = (
			document.get("definitions")
			if swagger
			else cast("dict[str, object]", document.get("components") or {}).get("schemas")
		)
		return cls(
			dict(cast("dict[str, Schema]", schemas or {})),
			SWAGGER_REF_PREFIX if swagger else OPENAPI_REF_PREFIX,
			dict(cast("dict[str, object]", document.get("paths") or {})),
			prefix_pattern,
		)

	def operation(self, method: str, path: str) -> dict[str, object] | None:
		"""The operation for ``method`` on a concrete request path. Literal templates win over templated
		ones (``/v2/gift-cards/activities`` is not ``/v2/gift-cards/{id}``)."""
		relative = self._relative(path)
		if relative is None:
			return None
		method = method.lower()
		for template in sorted(self.paths, key=lambda t: t.count("{")):
			operations = self.paths[template]
			pattern = "^" + TEMPLATE_PARAMETER.sub("[^/]+", re.escape(template)) + "$"
			if re.match(pattern, relative) and isinstance(operations, dict) and method in operations:
				operation = cast("dict[str, object]", operations)[method]
				return cast("dict[str, object]", operation) if isinstance(operation, dict) else None
		return None

	def response_schema(self, method: str, path: str, status: int = 200) -> Schema | None:
		"""The JSON schema of the operation's ``status`` response, or of its ``default`` response."""
		operation = self.operation(method, path)
		if operation is None:
			return None
		responses = cast("dict[str, object]", operation.get("responses") or {})
		key = str(status) if str(status) in responses else "default"
		return at(responses, (key, "content", "application/json", "schema")) or at(responses, (key, "schema"))

	def request_schema(self, method: str, path: str) -> Schema | None:
		operation = self.operation(method, path)
		return at(operation, ("requestBody", "content", "application/json", "schema")) if operation else None

	def query_parameters(self, method: str, path: str) -> dict[str, Schema]:
		"""{name: schema} of the operation's query parameters."""
		operation = self.operation(method, path) or {}
		return {
			str(cast("dict[str, object]", p)["name"]): cast(
				"Schema", cast("dict[str, object]", p).get("schema") or {}
			)
			for p in cast("list[object]", operation.get("parameters") or [])
			if isinstance(p, dict) and cast("dict[str, object]", p).get("in") == "query"
		}

	def _relative(self, path: str) -> str | None:
		if not self.prefix_pattern:
			return path
		relative, count = re.subn("^" + self.prefix_pattern, "", path, count=1)
		return relative if count == 1 else None


def at(value: object, keys: tuple[str, ...]) -> Schema | None:
	for key in keys:
		if not isinstance(value, dict) or key not in value:
			return None
		value = cast("dict[str, object]", value)[key]
	return cast("Schema", value) if isinstance(value, dict) else None
