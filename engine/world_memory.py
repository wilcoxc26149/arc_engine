"""Ingest ArcEngine story lore into Cognee and recall it later.

Dataset: arc_world_lore
Stack: FalkorDB + Postgres/pgvector + Redis (via scripts.stack_config)

Never calls ``forget(everything=True)`` — append-only so sibling datasets
(project_memory, write-back CI datasets) stay intact on the shared stack.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from stack_config import configure_stack, print_stack_banner  # noqa: E402

from engine.loader import load_world  # noqa: E402
from engine.lore import collect_lore_docs  # noqa: E402

DATASET = "arc_world_lore"


async def ingest_world_lore(
    world_path: str | Path | None = None,
    *,
    dataset: str = DATASET,
) -> dict[str, Any]:
    """Load the world, normalize story lore, and remember into Cognee."""
    path = Path(world_path) if world_path is not None else ROOT / "world"
    stack = configure_stack(use_redis_cache=True)
    print_stack_banner(stack)

    import cognee

    nodes = load_world(path)
    docs = collect_lore_docs(nodes)
    if not docs:
        raise ValueError(f"no story-lore documents found in {path}")

    print(
        f"Ingesting {len(docs)} lore document(s) into dataset '{dataset}' "
        "(append-only; no forget)...",
        flush=True,
    )
    await cognee.remember(docs, dataset_name=dataset, self_improvement=False)
    print("Ingest complete.", flush=True)
    return {
        "dataset": dataset,
        "documents": len(docs),
        "world": str(path),
        "stack": stack,
    }


async def ask_lore(
    question: str,
    *,
    datasets: list[str] | None = None,
):
    """Recall against world lore (default dataset: arc_world_lore)."""
    configure_stack(use_redis_cache=True)
    import cognee
    from cognee import SearchType

    targets = datasets or [DATASET]
    return await cognee.recall(
        question,
        datasets=targets,
        query_type=SearchType.GRAPH_COMPLETION,
    )


def format_results(results) -> str:
    lines: list[str] = []
    if not results:
        return (
            "(no results — run: python -u scripts/ingest_world_lore.py)"
        )
    for i, item in enumerate(results, 1):
        text = getattr(item, "text", None) or getattr(item, "answer", None) or str(item)
        safe = str(text).encode("ascii", errors="replace").decode("ascii")
        lines.append(f"[{i}] {safe}")
    return "\n\n".join(lines)
