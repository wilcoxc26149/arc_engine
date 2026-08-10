"""Normalize ArcEngine world nodes into provenance-stamped lore documents.

Pure helpers with no Cognee dependency — safe for offline CI and export.
"""

from __future__ import annotations

from typing import Any


DEFAULT_SOURCE = "arc_engine/world"


def is_story_lore(node_id: str, node: dict[str, Any] | None = None) -> bool:
    """Return True when ``node_id`` is story lore (not creation scaffolding).

    Skips traveler-creation nodes (``create_*``) and the runtime ``traveler``
    character. ``node`` is accepted for API symmetry but unused.
    """
    del node  # unused; kept for call-site clarity
    if not isinstance(node_id, str) or not node_id:
        return False
    if node_id == "traveler":
        return False
    if node_id.startswith("create_"):
        return False
    return True


def node_to_document(
    node_id: str,
    node: dict[str, Any],
    *,
    source: str = DEFAULT_SOURCE,
) -> str:
    """Render one validated world node as a provenance-stamped prose document."""
    node_type = node.get("type", "")
    title = node.get("title", "")
    text = node.get("text", "")
    attributes = node.get("attributes") or {}
    hooks = node.get("hooks") or []
    choices = node.get("choices") or []

    lines = [
        f"Id: {node_id}",
        f"Type: {node_type}",
        f"Title: {title}",
        f"Source: {source}",
    ]

    if attributes:
        lines.append("Attributes:")
        for key in sorted(attributes):
            value = attributes[key]
            if isinstance(value, list):
                rendered = ", ".join(str(item) for item in value)
            else:
                rendered = str(value)
            lines.append(f"  {key}: {rendered}")

    lines.append("")
    lines.append("Text:")
    lines.append(str(text))

    if hooks:
        lines.append("")
        lines.append("Hooks:")
        for hook in hooks:
            lines.append(f"  - {hook}")

    if choices:
        lines.append("")
        lines.append("Choices:")
        for choice in choices:
            label = choice.get("label", "")
            target = choice.get("id", "")
            lines.append(f"  - {label} -> {target}")

    return "\n".join(lines).rstrip() + "\n"


def collect_lore_records(
    nodes: dict[str, dict[str, Any]],
    *,
    source: str = DEFAULT_SOURCE,
) -> list[dict[str, str]]:
    """Return lore records ``{id, type, title, document}`` for story nodes."""
    records: list[dict[str, str]] = []
    for node_id in sorted(nodes):
        node = nodes[node_id]
        if not is_story_lore(node_id, node):
            continue
        records.append(
            {
                "id": node_id,
                "type": str(node.get("type", "")),
                "title": str(node.get("title", "")),
                "document": node_to_document(node_id, node, source=source),
            }
        )
    return records


def collect_lore_docs(
    nodes: dict[str, dict[str, Any]],
    *,
    source: str = DEFAULT_SOURCE,
) -> list[str]:
    """Return provenance-stamped documents for story-lore nodes only."""
    return [record["document"] for record in collect_lore_records(nodes, source=source)]
