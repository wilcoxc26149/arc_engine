#!/usr/bin/env python
"""Ingest ArcEngine story lore into Cognee dataset arc_world_lore."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.world_memory import DATASET, ingest_world_lore  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--world",
        type=Path,
        default=ROOT / "world",
        help="World directory or world.json (default: world/)",
    )
    parser.add_argument(
        "--dataset",
        default=DATASET,
        help=f"Cognee dataset name (default: {DATASET})",
    )
    args = parser.parse_args()
    result = await ingest_world_lore(args.world, dataset=args.dataset)
    print(
        f"dataset={result['dataset']} documents={result['documents']} "
        f"world={result['world']}"
    )


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    asyncio.run(main())
