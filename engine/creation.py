"""Expand data-driven traveler creation options into world nodes."""

from __future__ import annotations

from typing import Any


class CreationExpandError(ValueError):
    """Raised when creation option tables cannot be expanded into nodes."""


def expand_creation_options(
    nodes: dict[str, dict],
    options: dict[str, Any],
    *,
    source: str = "creation_options",
) -> dict[str, dict]:
    """Return a copy of ``nodes`` with option leaf nodes and hub choices filled.

    Expected ``options`` shape::

        {
          "stages": [
            {
              "hub": "create_begin",
              "prefix": "create_origin",
              "field": "origin",
              "next": "create_career",
              "next_label": "Continue",
              "node_type": "story",
              "options": [
                {
                  "id": "forest",
                  "label": "...",
                  "title": "...",
                  "text": "...",
                  "value": "forest edge"
                }
              ],
              "skip": {"id": "create_ready", "label": "No more"}  # optional
            }
          ]
        }

    For ``field == "traits"``, ``value`` is appended to the traveler traits list.
    """
    if not isinstance(options, dict):
        raise CreationExpandError(f"{source} must be a JSON object")
    stages = options.get("stages")
    if not isinstance(stages, list) or not stages:
        raise CreationExpandError(f"{source} requires a non-empty 'stages' list")

    expanded = {node_id: _copy_node(node) for node_id, node in nodes.items()}

    for index, stage in enumerate(stages):
        where = f"{source} stages[{index}]"
        if not isinstance(stage, dict):
            raise CreationExpandError(f"{where} must be an object")
        hub_id = _require_str(stage, "hub", where)
        prefix = _require_str(stage, "prefix", where)
        field = _require_str(stage, "field", where)
        next_id = _require_str(stage, "next", where)
        next_label = _require_str(stage, "next_label", where)
        node_type = stage.get("node_type", "story")
        if not isinstance(node_type, str) or not node_type:
            raise CreationExpandError(f"{where}.node_type must be a non-empty string")
        option_list = stage.get("options")
        if not isinstance(option_list, list) or not option_list:
            raise CreationExpandError(f"{where} requires a non-empty 'options' list")

        if hub_id not in expanded:
            raise CreationExpandError(
                f"{where}: hub {hub_id!r} not found in module nodes"
            )

        hub_choices: list[dict] = []
        for opt_index, option in enumerate(option_list):
            opt_where = f"{where}.options[{opt_index}]"
            if not isinstance(option, dict):
                raise CreationExpandError(f"{opt_where} must be an object")
            opt_id = _require_str(option, "id", opt_where)
            label = _require_str(option, "label", opt_where)
            title = _require_str(option, "title", opt_where)
            text = _require_str(option, "text", opt_where)
            value = option.get("value")
            if not isinstance(value, str) or not value:
                raise CreationExpandError(
                    f"{opt_where}.value must be a non-empty string"
                )

            node_id = f"{prefix}_{opt_id}"
            if node_id in expanded:
                raise CreationExpandError(
                    f"{opt_where}: generated node id {node_id!r} already exists"
                )

            if field == "traits":
                creation_patch: dict[str, Any] = {"traits": [value]}
            else:
                creation_patch = {field: value}

            expanded[node_id] = {
                "type": node_type,
                "title": title,
                "text": text,
                "attributes": {"creation": creation_patch},
                "hooks": [],
                "choices": [{"id": next_id, "label": next_label}],
            }
            hub_choices.append({"id": node_id, "label": label})

        skip = stage.get("skip")
        if skip is not None:
            if not isinstance(skip, dict):
                raise CreationExpandError(f"{where}.skip must be an object")
            skip_id = _require_str(skip, "id", f"{where}.skip")
            skip_label = _require_str(skip, "label", f"{where}.skip")
            hub_choices.append({"id": skip_id, "label": skip_label})

        expanded[hub_id]["choices"] = hub_choices

    return expanded


def _copy_node(node: dict) -> dict:
    return {
        "type": node.get("type"),
        "title": node.get("title"),
        "text": node.get("text"),
        "attributes": dict(node.get("attributes") or {}),
        "hooks": list(node.get("hooks") or []),
        "choices": [dict(c) for c in (node.get("choices") or [])],
    }


def _require_str(data: dict, key: str, where: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value:
        raise CreationExpandError(f"{where}.{key} must be a non-empty string")
    return value
