"""Load and validate ArcEngine world JSON files."""

from __future__ import annotations

import json
from pathlib import Path

from engine.schema import SchemaError, validate


class LoadError(ValueError):
    """Raised when a world file cannot be loaded or fails validation."""


def load_world(path: str | Path) -> dict[str, dict]:
    """Load a world JSON file and return a validated nodes dict.

    Ensures top-level ``nodes`` exists, validates every node, and checks that
    all choice targets resolve to existing node IDs.
    """
    world_path = Path(path)
    if not world_path.is_file():
        raise LoadError(f"world file not found: {world_path}")

    try:
        raw = json.loads(world_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise LoadError(f"invalid JSON in {world_path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise LoadError("world file must contain a JSON object")
    if "nodes" not in raw:
        raise LoadError("world file missing top-level 'nodes' key")
    if not isinstance(raw["nodes"], dict):
        raise LoadError("'nodes' must be an object mapping node IDs to nodes")

    nodes: dict[str, dict] = {}
    for node_id, node in raw["nodes"].items():
        if not isinstance(node_id, str) or not node_id:
            raise LoadError("node IDs must be non-empty strings")
        try:
            nodes[node_id] = validate(node, node_id=node_id)
        except SchemaError as exc:
            raise LoadError(str(exc)) from exc

    for node_id, node in nodes.items():
        for choice in node["choices"]:
            target = choice["id"]
            if target not in nodes:
                raise LoadError(
                    f"node {node_id!r} has choice targeting missing node {target!r}"
                )

    return nodes
