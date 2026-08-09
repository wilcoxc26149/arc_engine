"""Node schema validation and normalization for ArcEngine worlds."""

from __future__ import annotations

VALID_TYPES = frozenset({"story", "character", "location", "event", "item"})
REQUIRED_FIELDS = ("type", "title", "text")


class SchemaError(ValueError):
    """Raised when a node fails schema validation."""


def validate_choice(choice: object, *, node_id: str | None = None) -> dict:
    """Validate and normalize a single choice dict."""
    where = f" in node {node_id!r}" if node_id else ""
    if not isinstance(choice, dict):
        raise SchemaError(f"choice must be a dict{where}")
    if "id" not in choice or "label" not in choice:
        raise SchemaError(f"choice requires 'id' and 'label'{where}")
    if not isinstance(choice["id"], str) or not choice["id"]:
        raise SchemaError(f"choice 'id' must be a non-empty string{where}")
    if not isinstance(choice["label"], str) or not choice["label"]:
        raise SchemaError(f"choice 'label' must be a non-empty string{where}")
    return {"id": choice["id"], "label": choice["label"]}


def validate(node: dict, *, node_id: str | None = None) -> dict:
    """Validate required fields and normalize optional ones.

    Returns a new normalized node dict. Raises SchemaError on invalid input.
    """
    where = f" for node {node_id!r}" if node_id else ""
    if not isinstance(node, dict):
        raise SchemaError(f"node must be a dict{where}")

    for field in REQUIRED_FIELDS:
        if field not in node:
            raise SchemaError(f"missing required field {field!r}{where}")

    node_type = node["type"]
    if node_type not in VALID_TYPES:
        raise SchemaError(
            f"invalid type {node_type!r}{where}; "
            f"expected one of {sorted(VALID_TYPES)}"
        )

    title = node["title"]
    text = node["text"]
    if not isinstance(title, str) or not title:
        raise SchemaError(f"'title' must be a non-empty string{where}")
    if not isinstance(text, str):
        raise SchemaError(f"'text' must be a string{where}")

    attributes = node.get("attributes", {})
    if attributes is None:
        attributes = {}
    if not isinstance(attributes, dict):
        raise SchemaError(f"'attributes' must be a dict{where}")

    hooks = node.get("hooks", [])
    if hooks is None:
        hooks = []
    if not isinstance(hooks, list) or not all(isinstance(h, str) for h in hooks):
        raise SchemaError(f"'hooks' must be a list of strings{where}")

    raw_choices = node.get("choices", [])
    if raw_choices is None:
        raw_choices = []
    if not isinstance(raw_choices, list):
        raise SchemaError(f"'choices' must be a list{where}")
    choices = [validate_choice(c, node_id=node_id) for c in raw_choices]

    return {
        "type": node_type,
        "title": title,
        "text": text,
        "attributes": attributes,
        "hooks": list(hooks),
        "choices": choices,
    }
