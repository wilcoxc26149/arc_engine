"""Unit tests for ArcEngine loader and World traversal."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine.loader import LoadError, load_world
from engine.world import World, WorldError

ROOT = Path(__file__).resolve().parents[1]
WORLD_PATH = ROOT / "world" / "world.json"


def _write_world(tmp_path: Path, nodes: dict) -> Path:
    path = tmp_path / "world.json"
    path.write_text(json.dumps({"nodes": nodes}), encoding="utf-8")
    return path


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
    nodes = load_world(WORLD_PATH)
    assert "start" in nodes
    assert nodes["start"]["title"] == "Crossroads"
    assert nodes["start"]["choices"]


def test_get_and_choices():
    world = World(WORLD_PATH)
    node = world.get("start")
    assert node["type"] == "story"
    choices = world.choices("start")
    assert len(choices) == 2
    assert world.current is None
    assert world.history == []


def test_step_updates_current_and_history():
    world = World(WORLD_PATH)
    world.step("start")
    world.step("lantern_trail")
    world.step("cottage")
    assert world.current == "cottage"
    assert world.history == ["start", "lantern_trail", "cottage"]


def test_missing_node_raises():
    world = World(WORLD_PATH)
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
    world = World(WORLD_PATH)
    world.get("start")
    world.choices("start")
    assert world.history == []
    assert world.current is None
