# Jenkins — suggested usage

ArcEngine is a deterministic world loader and traversal core. Unlike
`cognee_write_back_loop` (where Jenkins *runs* the product loop), Jenkins here
**gates the engine** — prove the graph and API stay correct.

Your Jenkins is on host port **8081** (`http://localhost:8081`). Prefer the
same `windows-host` agent label used by the write-back job.

## Pipeline (implemented)

[`Jenkinsfile`](../Jenkinsfile) runs these stages on `windows-host`:

1. **Checkout + Setup** — create/activate `.venv`, `pip install -r requirements.txt`
2. **Validate world** — `python scripts/validate_world.py` (merge modules + schema + choice targets)
3. **Unit tests** — `python -m pytest -q` ([`tests/test_world.py`](../tests/test_world.py))
4. **Traversal smoke** — `python scripts/smoke_traversal.py` walks
   creation → `traveler` → `start → lantern_trail → cottage`, asserts the
   traveler draft/node, and writes `artifacts/traversal-report.txt`
5. **Archive** — fingerprints `artifacts/traversal-report.txt`

No LLM credentials are required.

## What not to use Jenkins for yet

- Interactive `python main.py` (stdin / REPL)
- Gradio UI jobs (`python -m engine.ui` / `requirements-ui.txt` — local demo only;
  see [gradio-ui.md](gradio-ui.md))
- Live Cognee ingest/ask (`scripts/ingest_world_lore.py`, `scripts/ask_lore.py`) —
  needs the shared Falkor/Postgres/Redis stack and `requirements-cognee.txt`

Offline lore export (`scripts/export_world_lore.py`) is safe to add to this gate
later if desired; it does not require Cognee.

## Later split

Keep this job as a fast PR/gate pipeline. A second scheduled “product loop” job
can run Cognee world-lore ingest (see [cognee-lore.md](cognee-lore.md)) —
same CI-vs-product split as the write-back repo.

## Live job

| | |
|---|---|
| **Job name** | `arc-engine-ci` |
| **URL** | `http://localhost:8081/job/arc-engine-ci/` |
| **Status** | Created; pipeline passes (validate → pytest → creation+traversal smoke → archive) |
| **Agent** | `windows-host` |
| **Definition** | Pipeline script from SCM → this repo’s `Jenkinsfile` on `*/master` |

## Recreate the Pipeline job

If you need to recreate it from scratch:

1. New Item → Pipeline → name **`arc-engine-ci`**
2. Pipeline → Definition: **Pipeline script from SCM**
3. SCM: Git → `https://github.com/wilcoxc26149/arc_engine.git`
4. Branch: `*/master`
5. Script Path: `Jenkinsfile`
6. Save → **Build Now**

## Local equivalent

```bat
python -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt
python scripts\validate_world.py
python -m pytest -q
python scripts\smoke_traversal.py
```
