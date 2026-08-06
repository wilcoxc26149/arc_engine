"""World graph API with deterministic traversal and history tracking."""

from __future__ import annotations

from pathlib import Path

from engine.loader import load_world
from engine.schema import validate as validate_node


class WorldError(KeyError):
    """Raised when a requested node ID is missing from the world."""


class World:
    """Loaded world graph with traversal state.

    ``step`` is the only mutator of ``current`` and ``history``.
    """

    def __init__(self, path: str | Path = "world/world.json") -> None:
        self.path = Path(path)
        self._nodes = load_world(self.path)
        self.current: str | None = None
        self.history: list[str] = []

    def validate(self, node: dict) -> dict:
        """Normalize and validate a node dict. Raises on invalid input."""
        return validate_node(node)

    def get(self, node_id: str) -> dict:
        """Return the node for ``node_id`` without changing traversal state."""
        try:
            return self._nodes[node_id]
        except KeyError as exc:
            raise WorldError(f"unknown node id: {node_id!r}") from exc

    def choices(self, node_id: str) -> list[dict]:
        """Return the choices list for ``node_id``."""
        return self.get(node_id)["choices"]

    def step(self, node_id: str) -> dict:
        """Move to ``node_id``, append it to history, and return the node."""
        node = self.get(node_id)
        self.current = node_id
        self.history.append(node_id)
        return node

    @property
    def nodes(self) -> dict[str, dict]:
        """Read-only view of all loaded nodes."""
        return self._nodes
