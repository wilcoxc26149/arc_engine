"""Headless traversal smoke: creation + forest path, write report artifact."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.world import World, WorldError

WORLD_PATH = ROOT / "world"
REPORT_PATH = ROOT / "artifacts" / "traversal-report.txt"

# Fixed path: traveler creation, then lantern branch into the cottage.
EXPECTED_PATH = [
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

SMOKE_NAME = "Smoke Traveler"


def main() -> int:
    world = World(WORLD_PATH)
    try:
        world.set_traveler_name(SMOKE_NAME)
        for node_id in EXPECTED_PATH:
            world.step(node_id)
    except WorldError as exc:
        print(f"SMOKE FAIL: {exc}", file=sys.stderr)
        return 1

    if world.history != EXPECTED_PATH:
        print(
            f"SMOKE FAIL: history {world.history!r} != {EXPECTED_PATH!r}",
            file=sys.stderr,
        )
        return 1

    if world.current != EXPECTED_PATH[-1]:
        print(
            f"SMOKE FAIL: current {world.current!r} != {EXPECTED_PATH[-1]!r}",
            file=sys.stderr,
        )
        return 1

    expected_traveler = {
        "name": SMOKE_NAME,
        "origin": "forest edge",
        "career": "wanderer",
        "defining_event": "They walk under an unkept promise that still binds them.",
        "traits": ["watchful", "curious"],
    }
    for key, value in expected_traveler.items():
        if world.traveler.get(key) != value:
            print(
                f"SMOKE FAIL: traveler[{key!r}]={world.traveler.get(key)!r} "
                f"!= {value!r}",
                file=sys.stderr,
            )
            return 1

    traveler = world.get("traveler")
    if traveler["title"] != SMOKE_NAME:
        print(
            f"SMOKE FAIL: traveler title {traveler['title']!r} != {SMOKE_NAME!r}",
            file=sys.stderr,
        )
        return 1
    if traveler["attributes"].get("traits") != expected_traveler["traits"]:
        print(
            f"SMOKE FAIL: traveler node traits "
            f"{traveler['attributes'].get('traits')!r} != "
            f"{expected_traveler['traits']!r}",
            file=sys.stderr,
        )
        return 1

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    report = "\n".join(
        [
            "ArcEngine traversal smoke",
            f"timestamp_utc: {stamp}",
            f"world: {WORLD_PATH}",
            f"path: {' -> '.join(world.history)}",
            f"current: {world.current}",
            f"traveler: {world.traveler_sheet().replace(chr(10), ' | ')}",
            "result: PASS",
            "",
        ]
    )
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
