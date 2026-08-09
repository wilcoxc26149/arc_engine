"""World graph API with deterministic traversal and history tracking."""

from __future__ import annotations

from pathlib import Path

from engine.loader import load_world
from engine.schema import validate as validate_node


class WorldError(KeyError):
    """Raised when a requested node ID is missing from the world."""


class World:
    """Loaded world graph with traversal state.

    ``step`` mutates ``current``, ``history``, and the traveler draft when a
    node carries ``attributes.creation`` (and may finalize a ``traveler`` node).
    """

    def __init__(self, path: str | Path = "world") -> None:
        self.path = Path(path)
        self._nodes = load_world(self.path)
        self.current: str | None = None
        self.history: list[str] = []
        self.traveler: dict = {"traits": []}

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

    def set_traveler_name(self, name: str) -> None:
        """Set the traveler's display name (used during character creation)."""
        cleaned = name.strip()
        if not cleaned:
            raise WorldError("traveler name must be a non-empty string")
        self.traveler["name"] = cleaned

    def traveler_sheet(self) -> str:
        """Return a short plain-text summary of the traveler draft."""
        traits = self.traveler.get("traits") or []
        trait_text = ", ".join(traits) if traits else "still forming"
        return "\n".join(
            [
                f"Name: {self.traveler.get('name', 'Traveler')}",
                f"Origin: {self.traveler.get('origin', '—')}",
                f"Career: {self.traveler.get('career', '—')}",
                f"Defining event: {self.traveler.get('defining_event', '—')}",
                f"Traits: {trait_text}",
            ]
        )

    def step(self, node_id: str) -> dict:
        """Move to ``node_id``, append it to history, and return the node."""
        node = self.get(node_id)
        self._apply_creation(node.get("attributes", {}))
        if node.get("attributes", {}).get("finalize_traveler"):
            self._finalize_traveler()
        self.current = node_id
        self.history.append(node_id)
        return node

    def _apply_creation(self, attributes: dict) -> None:
        patch = attributes.get("creation")
        if not isinstance(patch, dict):
            return
        for key, value in patch.items():
            if key == "traits":
                traits = self.traveler.setdefault("traits", [])
                values = value if isinstance(value, list) else [value]
                for trait in values:
                    if isinstance(trait, str) and trait and trait not in traits:
                        traits.append(trait)
            elif isinstance(value, str) and value:
                self.traveler[key] = value

    def _finalize_traveler(self) -> None:
        name = self.traveler.get("name") or "Traveler"
        origin = self.traveler.get("origin") or "unknown parts"
        career = self.traveler.get("career") or "wanderer"
        defining = self.traveler.get("defining_event") or "Their story is still opening."
        traits = list(self.traveler.get("traits") or [])
        trait_text = ", ".join(traits) if traits else "still forming"
        text = (
            f"{name} comes from {origin}, shaped by work as a {career}. "
            f"{defining} They carry these traits: {trait_text}."
        )
        self._nodes["traveler"] = validate_node(
            {
                "type": "character",
                "title": name,
                "text": text,
                "attributes": {
                    "origin": origin,
                    "career": career,
                    "defining_event": defining,
                    "traits": traits,
                },
                "hooks": ["A traveler pauses at the forest edge."],
                "choices": [
                    {"id": "start", "label": "Enter the forest"},
                ],
            },
            node_id="traveler",
        )

    @property
    def nodes(self) -> dict[str, dict]:
        """Read-only view of all loaded nodes."""
        return self._nodes
