"""Unit tests for story-lore normalization (offline; no Cognee)."""

from __future__ import annotations

from pathlib import Path

from engine.loader import load_world
from engine.lore import (
    collect_lore_docs,
    collect_lore_records,
    is_story_lore,
    node_to_document,
)

ROOT = Path(__file__).resolve().parents[1]
WORLD_DIR = ROOT / "world"


def test_is_story_lore_filters_creation_and_traveler():
    assert is_story_lore("mira", {"type": "character"}) is True
    assert is_story_lore("start", {"type": "story"}) is True
    assert is_story_lore("create_begin") is False
    assert is_story_lore("create_origin_forest") is False
    assert is_story_lore("traveler") is False
    assert is_story_lore("") is False


def test_node_to_document_includes_provenance_and_body():
    node = {
        "type": "item",
        "title": "Mira's Journal",
        "text": "A cloth-bound journal.",
        "attributes": {"owner": "mira", "found_at": "cottage"},
        "hooks": ["Someone left in a hurry."],
        "choices": [{"id": "mira", "label": "Read the unfinished entry"}],
    }
    doc = node_to_document("mira_journal", node)
    assert "Id: mira_journal" in doc
    assert "Type: item" in doc
    assert "Title: Mira's Journal" in doc
    assert "Source: arc_engine/world" in doc
    assert "owner: mira" in doc
    assert "found_at: cottage" in doc
    assert "A cloth-bound journal." in doc
    assert "Someone left in a hurry." in doc
    assert "Read the unfinished entry -> mira" in doc


def test_sample_world_lore_excludes_creation_includes_mira():
    nodes = load_world(WORLD_DIR)
    records = collect_lore_records(nodes)
    ids = {record["id"] for record in records}

    assert "mira" in ids
    assert "mira_journal" in ids
    assert "start" in ids
    assert "cottage" in ids
    assert "create_begin" not in ids
    assert not any(node_id.startswith("create_") for node_id in ids)
    assert "traveler" not in ids

    mira = next(record for record in records if record["id"] == "mira")
    assert mira["type"] == "character"
    assert "Id: mira" in mira["document"]
    assert "Lantern Keeper" in mira["document"]

    docs = collect_lore_docs(nodes)
    assert len(docs) == len(records)
    assert all(isinstance(doc, str) and doc.strip() for doc in docs)
