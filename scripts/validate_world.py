"""Validate world/world.json; exit non-zero on load/schema errors."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.loader import LoadError, load_world


def main() -> int:
    world_path = ROOT / "world" / "world.json"
    try:
        nodes = load_world(world_path)
    except LoadError as exc:
        print(f"VALIDATE FAIL: {exc}", file=sys.stderr)
        return 1

    print(f"VALIDATE OK: {len(nodes)} nodes in {world_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
