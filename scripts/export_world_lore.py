"""Export story-lore documents from the world graph (offline; no Cognee)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.loader import LoadError, load_world
from engine.lore import collect_lore_records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--world",
        type=Path,
        default=ROOT / "world",
        help="World directory or world.json (default: world/)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "artifacts" / "world-lore.jsonl",
        help="Output JSONL path (default: artifacts/world-lore.jsonl)",
    )
    args = parser.parse_args()

    try:
        nodes = load_world(args.world)
    except LoadError as exc:
        print(f"EXPORT FAIL: {exc}", file=sys.stderr)
        return 1

    records = collect_lore_records(nodes)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"EXPORT OK: {len(records)} lore document(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
