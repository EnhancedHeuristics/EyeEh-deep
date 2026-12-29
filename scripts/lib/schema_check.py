"""Zero-dependency subset JSON Schema Draft 2020-12 validator."""

from __future__ import annotations

import re
from typing import Any


def _is_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return False


def _validate_node(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    if "oneOf" in schema:
        matches = 0
        for branch in schema["oneOf"]:
            branch_errs: list[str] = []
            _validate_node(value, branch, path, branch_errs)
            if not branch_errs:
                matches += 1
        if matches != 1:
            errors.append(f"{path}: value {value!r} matched {matches} oneOf branches (expected 1)")
        return

    if "anyOf" in schema:
        matched = False
        for branch in schema["anyOf"]:
            branch_errs = []
            _validate_node(value, branch, path, branch_errs)
            if not branch_errs:
                matched = True
                break
        if not matched:
            errors.append(f"{path}: value {value!r} matched no anyOf branches")
        return

    expected_type = schema.get("type")
    if isinstance(expected_type, str):
        if not _is_type(value, expected_type):
            errors.append(f"{path}: expected type {expected_type}, got {type(value).__name__} ({value!r})")
            return
    elif isinstance(expected_type, list):
        if not any(_is_type(value, t) for t in expected_type):
            errors.append(f"{path}: expected one of types {expected_type}, got {type(value).__name__}")
            return

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value {value!r} is not one of {schema['enum']}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: length {len(value)} < minLength {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: length {len(value)} > maxLength {schema['maxLength']}")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            errors.append(f"{path}: {value!r} does not match pattern {schema['pattern']!r}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: value {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: value {value} > maximum {schema['maximum']}")

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: {len(value)} items < minItems {schema['minItems']}")
        if schema.get("uniqueItems"):
            seen: list[Any] = []
            for item in value:
                if item in seen:
                    errors.append(f"{path}: duplicate item {item!r} violates uniqueItems")
                    break
                seen.append(item)
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(value):
                _validate_node(item, item_schema, f"{path}[{idx}]", errors)

    if isinstance(value, dict):
        props = schema.get("properties", {})
        for req in schema.get("required", []):
            if req not in value:
                errors.append(f"{path}: missing required property {req!r}")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: unexpected additional property {key!r}")
        for key, prop_schema in props.items():
            if key in value:
                sub_path = key if path == "<root>" else f"{path}.{key}"
                _validate_node(value[key], prop_schema, sub_path, errors)


def validate_against_schema(value: Any, schema: dict[str, Any]) -> list[str]:
    """Return a list of human-readable schema validation error strings (empty if valid)."""
    errors: list[str] = []
    _validate_node(value, schema, "<root>", errors)
    return errors
