# Cognee world lore

Ingest ArcEngine story nodes into Cognee dataset **`arc_world_lore`** and recall them later.

## Split

| Path | Needs Cognee stack? | Purpose |
|------|---------------------|---------|
| `engine/lore.py` + `scripts/export_world_lore.py` | No | Normalize / export lore for CI and inspection |
| `engine/world_memory.py` + ingest/ask CLIs | Yes | Live `remember` / `recall` |

`arc-engine-ci` stays offline (pytest + validate + smoke). Live ingest is a future separate Jenkins job — same CI-vs-product split as `cognee_write_back_loop`.

## What gets ingested

Story lore only:

- Included: forest locations, Mira arc, items, events, etc.
- Excluded: `create_*` traveler-creation scaffolding and the runtime `traveler` node

## Dataset / stack

- Dataset: `arc_world_lore` (separate from `project_memory` and write-back datasets)
- Stack: same FalkorDB + Postgres/pgvector + Redis as `cognee_falkordb` — reuse that compose; do not run a second stack
- Ingest is **append-only**. Scripts never call `forget(everything=True)`, so sibling datasets on the shared stores stay intact.

## Setup

```bat
pip install -r requirements-cognee.txt
copy .env.example .env
REM edit .env — set LLM_API_KEY; point DB_*/GRAPH_*/CACHE_* at the shared stack
```

`requirements-cognee.txt` pins **Cognee 1.2.2** with Falkor adapter **0.3.1**. Newer Cognee (1.3+) passes `source_ref_key` into `add_nodes`, which the published adapter does not accept yet — same pin as `cognee_write_back_loop`.

Ensure the cognee_falkordb docker stack is up before ingest/ask. Set `ENABLE_BACKEND_ACCESS_CONTROL=false` (default in `.env.example`) so Falkor is not paired with unsupported multi-user handlers.

### Alembic / shared Postgres

All apps that share `DB_NAME=cognee` must use the **same Cognee minor** (here 1.2.2). If you briefly ran Cognee 1.4 against that database, Alembic may be stamped at an unknown revision (e.g. `d4e6f8a0b2c3`) and 1.2.2 will fail with `Can't locate revision`.

Restore the 1.2.2 head stamp (shared DB — coordinate with write-back / falkordb demos):

```bat
.\.venv\Scripts\python.exe -c "import os,asyncio,asyncpg; from pathlib import Path; from dotenv import load_dotenv; load_dotenv(Path('.env'));
async def main():
  c=await asyncpg.connect(host=os.getenv('DB_HOST','localhost'),port=int(os.getenv('DB_PORT','5432')),user=os.getenv('DB_USERNAME','cognee'),password=os.getenv('DB_PASSWORD','cognee'),database=os.getenv('DB_NAME','cognee'))
  print(await c.fetch('SELECT version_num FROM alembic_version'))
  await c.execute(\"UPDATE alembic_version SET version_num = $1\", 'aa753a730673')
  print(await c.fetch('SELECT version_num FROM alembic_version'))
  await c.close()
asyncio.run(main())"
```

Then re-run ingest.

## Commands

Export (offline):

```bat
python scripts\export_world_lore.py
REM → artifacts\world-lore.jsonl
```

Ingest (live stack):

```bat
python -u scripts\ingest_world_lore.py
```

Ask:

```bat
python -u scripts\ask_lore.py "Who is Mira?"
```

## Layout

- `engine/lore.py` — filter + `node_to_document` + collect helpers
- `engine/world_memory.py` — `ingest_world_lore` / `ask_lore`
- `scripts/stack_config.py` — Falkor / Postgres / Redis wiring
- `scripts/export_world_lore.py`, `ingest_world_lore.py`, `ask_lore.py`
- `requirements-cognee.txt` — optional deps (not used by `arc-engine-ci`)
