"""Unit tests for ArcEngine loader and World traversal."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine.loader import LoadError, load_world
from engine.world import World, WorldError

ROOT = Path(__file__).resolve().parents[1]
WORLD_DIR = ROOT / "world"


def _write_world(tmp_path: Path, nodes: dict) -> Path:
    path = tmp_path / "world.json"
    path.write_text(json.dumps({"nodes": nodes}), encoding="utf-8")
    return path


def _write_manifest_world(tmp_path: Path, modules: dict[str, dict]) -> Path:
    """Write module files and a manifest; return the world directory."""
    includes = []
    for name, nodes in modules.items():
        rel = Path(name)
        dest = tmp_path / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps({"nodes": nodes}), encoding="utf-8")
        includes.append(rel.as_posix())
    (tmp_path / "world.json").write_text(
        json.dumps({"includes": includes}),
        encoding="utf-8",
    )
    return tmp_path


def _story_node(
    title: str = "Title",
    text: str = "Text",
    choices: list | None = None,
) -> dict:
    return {
        "type": "story",
        "title": title,
        "text": text,
        "choices": choices or [],
    }


def test_load_sample_world():
    nodes = load_world(WORLD_DIR)
    assert "start" in nodes
    assert nodes["start"]["title"] == "Crossroads"
    assert nodes["start"]["choices"]
    assert "create_begin" in nodes
    assert "mira" in nodes


def test_load_sample_world_via_manifest_file():
    nodes = load_world(WORLD_DIR / "world.json")
    assert len(nodes) == len(load_world(WORLD_DIR))


def test_get_and_choices():
    world = World(WORLD_DIR)
    node = world.get("start")
    assert node["type"] == "story"
    choices = world.choices("start")
    assert len(choices) == 2
    assert world.current is None
    assert world.history == []


def test_step_updates_current_and_history():
    world = World(WORLD_DIR)
    world.step("start")
    world.step("lantern_trail")
    world.step("cottage")
    assert world.current == "cottage"
    assert world.history == ["start", "lantern_trail", "cottage"]


def test_missing_node_raises():
    world = World(WORLD_DIR)
    with pytest.raises(WorldError, match="unknown node id"):
        world.get("does_not_exist")
    with pytest.raises(WorldError, match="unknown node id"):
        world.step("does_not_exist")
    assert world.history == []
    assert world.current is None


def test_broken_choice_target_fails_at_load(tmp_path: Path):
    path = _write_world(
        tmp_path,
        {
            "start": _story_node(
                choices=[{"id": "missing", "label": "Go nowhere"}]
            )
        },
    )
    with pytest.raises(LoadError, match="missing node"):
        load_world(path)


def test_missing_required_field_fails_at_load(tmp_path: Path):
    path = _write_world(
        tmp_path,
        {"start": {"type": "story", "title": "Only title"}},
    )
    with pytest.raises(LoadError, match="missing required field"):
        load_world(path)


def test_get_does_not_mutate_history():
    world = World(WORLD_DIR)
    world.get("start")
    world.choices("start")
    assert world.history == []
    assert world.current is None


def test_manifest_merges_modules(tmp_path: Path):
    world_dir = _write_manifest_world(
        tmp_path,
        {
            "a.json": {
                "start": _story_node(
                    choices=[{"id": "other", "label": "Go"}]
                )
            },
            "chars/b.json": {
                "other": _story_node(title="Other", text="Across modules.")
            },
        },
    )
    nodes = load_world(world_dir)
    assert set(nodes) == {"start", "other"}
    assert nodes["other"]["title"] == "Other"


def test_duplicate_node_id_across_modules_fails(tmp_path: Path):
    world_dir = _write_manifest_world(
        tmp_path,
        {
            "a.json": {"start": _story_node()},
            "b.json": {"start": _story_node(title="Dup")},
        },
    )
    with pytest.raises(LoadError, match="duplicate node id"):
        load_world(world_dir)


def test_cross_module_missing_target_fails(tmp_path: Path):
    world_dir = _write_manifest_world(
        tmp_path,
        {
            "a.json": {
                "start": _story_node(
                    choices=[{"id": "missing", "label": "Nope"}]
                )
            },
            "b.json": {"ok": _story_node()},
        },
    )
    with pytest.raises(LoadError, match="missing node"):
        load_world(world_dir)


def test_creation_stamps_traveler_draft(tmp_path: Path):
    path = _write_world(
        tmp_path,
        {
            "origin": {
                "type": "story",
                "title": "Origin",
                "text": "From the hills.",
                "attributes": {"creation": {"origin": "hills"}},
                "choices": [{"id": "career", "label": "Next"}],
            },
            "career": {
                "type": "story",
                "title": "Career",
                "text": "A scribe.",
                "attributes": {
                    "creation": {"career": "scribe", "traits": ["watchful"]}
                },
                "choices": [{"id": "ready", "label": "Ready"}],
            },
            "ready": {
                "type": "story",
                "title": "Ready",
                "text": "Done.",
                "attributes": {
                    "creation": {"defining_event": "A promise left open."},
                    "finalize_traveler": True,
                },
                "choices": [{"id": "traveler", "label": "See yourself"}],
            },
            "traveler": {
                "type": "character",
                "title": "Traveler",
                "text": "Placeholder.",
                "choices": [],
            },
            "start": _story_node(),
        },
    )
    world = World(path)
    world.set_traveler_name("Ash")
    world.step("origin")
    world.step("career")
    world.step("ready")
    assert world.traveler["name"] == "Ash"
    assert world.traveler["origin"] == "hills"
    assert world.traveler["career"] == "scribe"
    assert world.traveler["defining_event"] == "A promise left open."
    assert world.traveler["traits"] == ["watchful"]
    traveler = world.get("traveler")
    assert traveler["type"] == "character"
    assert traveler["title"] == "Ash"
    assert "hills" in traveler["text"]
    assert traveler["attributes"]["traits"] == ["watchful"]


def test_sample_world_has_creation_entry():
    nodes = load_world(WORLD_DIR)
    assert "create_begin" in nodes
    assert "traveler" in nodes
    assert nodes["create_ready"]["attributes"].get("finalize_traveler") is True


# Fixed creation → forest path (same spine as scripts/smoke_traversal.py).
SAMPLE_CREATION_PATH = [
    "create_begin",
    "create_origin_forest",
    "create_career",
    "create_career_wanderer",
    "create_event",
    "create_event_promise",
    "create_trait",
    "create_trait_watchful",
    "create_trait_second",
    "create_trait2_curious",
    "create_ready",
    "traveler",
    "start",
    "lantern_trail",
    "cottage",
]


def test_sample_world_creation_to_cottage():
    world = World(WORLD_DIR)
    world.set_traveler_name("Test Traveler")
    for node_id in SAMPLE_CREATION_PATH:
        world.step(node_id)

    assert world.history == SAMPLE_CREATION_PATH
    assert world.current == "cottage"
    assert world.traveler == {
        "traits": ["watchful", "curious"],
        "name": "Test Traveler",
        "origin": "forest edge",
        "career": "wanderer",
        "defining_event": "They walk under an unkept promise that still binds them.",
    }
    traveler = world.get("traveler")
    assert traveler["title"] == "Test Traveler"
    assert traveler["attributes"]["career"] == "wanderer"
    assert "Enter the forest" in [c["label"] for c in traveler["choices"]]


def test_set_traveler_name_rejects_blank():
    world = World(WORLD_DIR)
    with pytest.raises(WorldError, match="non-empty"):
        world.set_traveler_name("   ")


def test_creation_options_expand_into_nodes():
    nodes = load_world(WORLD_DIR)
    assert "create_origin_forest" in nodes
    assert nodes["create_origin_forest"]["attributes"]["creation"]["origin"] == (
        "forest edge"
    )
    begin_choices = {c["id"] for c in nodes["create_begin"]["choices"]}
    assert begin_choices == {
        "create_origin_forest",
        "create_origin_harbor",
        "create_origin_hills",
    }
    second_choices = {c["id"] for c in nodes["create_trait_second"]["choices"]}
    assert "create_ready" in second_choices
    assert "create_trait2_curious" in second_choices


def test_creation_options_inline_expand(tmp_path: Path):
    path = tmp_path / "world.json"
    path.write_text(
        json.dumps(
            {
                "creation_options": {
                    "stages": [
                        {
                            "hub": "create_begin",
                            "prefix": "create_origin",
                            "field": "origin",
                            "next": "create_ready",
                            "next_label": "Done",
                            "options": [
                                {
                                    "id": "marsh",
                                    "label": "From the marsh",
                                    "title": "Marsh",
                                    "text": "Wet feet.",
                                    "value": "marsh",
                                }
                            ],
                        }
                    ]
                },
                "nodes": {
                    "create_begin": _story_node(choices=[]),
                    "create_ready": _story_node(
                        title="Ready",
                        text="Go.",
                        choices=[{"id": "traveler", "label": "See"}],
                    ),
                    "traveler": {
                        "type": "character",
                        "title": "Traveler",
                        "text": "Placeholder.",
                        "attributes": {"finalize_traveler": True},
                        "choices": [],
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    # finalize on traveler is ignored here; just ensure expansion works
    nodes = load_world(path)
    assert "create_origin_marsh" in nodes
    assert nodes["create_begin"]["choices"][0]["id"] == "create_origin_marsh"
    assert nodes["create_origin_marsh"]["attributes"]["creation"]["origin"] == "marsh"

