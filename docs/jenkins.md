# Jenkins — suggested usage

ArcEngine is a deterministic world loader and traversal core. Unlike
`cognee_write_back_loop` (where Jenkins *runs* the product loop), Jenkins here
should **gate the engine** — prove the graph and API stay correct.

Your Jenkins is on host port **8081** (`http://localhost:8081`). Prefer the
same `windows-host` agent label used by the write-back job.

## Best use right now: CI for the core

Recommended pipeline stages:

1. **Checkout + venv** — create/activate `.venv`, install from `requirements.txt`
   (stdlib-only today; still keeps the job pattern consistent).
2. **Validate world** — load `world/world.json` through `engine.loader.load_world`
   (or `World(...)`). Fail the build on schema errors or broken choice targets.
3. **Unit tests** — cover `get` / `step` / history / missing node / bad choice
   target once a `tests/` suite exists.
4. **Headless traversal smoke** — script a fixed path (e.g.
   `start → lantern_trail → cottage`) and assert the history list. Do **not**
   run interactive `main.py` (it needs stdin).

Optional: archive a short `artifacts/traversal-report.txt` for build history
parity with other jobs.

## What not to use Jenkins for yet

- Interactive `python main.py` (stdin / REPL)
- Gradio UI jobs (`engine/ui.py` is still a stub)
- LLM or Cognee write-back (add a **separate** job only when those layers exist)

## Later split

Keep this job as a fast PR/gate pipeline. When ArcEngine gains agentic world
expansion or Cognee ingestion, add a second scheduled “product loop” job —
same CI-vs-product split as the write-back repo.

## Create the Pipeline job

1. New Item → Pipeline → name e.g. `arc-engine-ci`
2. Pipeline → Definition: **Pipeline script from SCM**
3. SCM: Git → your `arc_engine` remote
4. Branch: `*/master` (or `*/main` once renamed)
5. Script Path: `Jenkinsfile` (add when you wire the pipeline)
6. Save → **Build Now**

No LLM credentials are required for the core CI job.
