"""Headless traversal smoke: walk a fixed path and write a report artifact."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.world import World, WorldError

WORLD_PATH = ROOT / "world" / "world.json"
REPORT_PATH = ROOT / "artifacts" / "traversal-report.txt"

# Fixed path through the sample world (lantern branch).
EXPECTED_PATH = ["start", "lantern_trail", "cottage"]


def main() -> int:
    world = World(WORLD_PATH)
    try:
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

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    report = "\n".join(
        [
            "ArcEngine traversal smoke",
            f"timestamp_utc: {stamp}",
            f"world: {WORLD_PATH}",
            f"path: {' -> '.join(world.history)}",
            f"current: {world.current}",
            "result: PASS",
            "",
        ]
    )
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
