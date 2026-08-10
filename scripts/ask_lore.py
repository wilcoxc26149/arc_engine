#!/usr/bin/env python
"""Ask ArcEngine world lore in Cognee (default dataset: arc_world_lore)."""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.world_memory import DATASET, ask_lore, format_results  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "question",
        nargs="+",
        help="Question to recall from world lore",
    )
    parser.add_argument(
        "--datasets",
        nargs="+",
        default=None,
        help=f"Cognee dataset name(s) (default: {DATASET})",
    )
    args = parser.parse_args()
    question = " ".join(args.question)
    datasets = args.datasets or [DATASET]
    print(f"datasets={','.join(datasets)}")
    print(f"q: {question}\n")
    results = await ask_lore(question, datasets=datasets)
    print(format_results(results))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    asyncio.run(main())
