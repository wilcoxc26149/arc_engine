# ArcEngine — status

Living checklist for what is done and what is next. Update this when work lands or priorities shift.

When returning to this project, say **Backlog** (or ask what to work on). The agent reads this file and offers **Next** items as choices before starting work.

## Done

### Core engine
- [x] World graph schema (`story | character | location | event | item`)
- [x] Loader validation (schema + choice targets)
- [x] `World` traversal API (`get` / `choices` / `step` / history)
- [x] CLI harness (`main.py`)

### World content
- [x] Forest path: crossroads → lantern / ridge → cottage
- [x] Mira character arc (journal item, ledger, oath, footfalls)
- [x] Modular world files (`world.json` manifest + modules)

### Traveler creation
- [x] Graph-driven traveler creation (name → origin → career → event → traits)
- [x] Draft stamping via `attributes.creation` + `finalize_traveler`
- [x] Data-driven creation options (`creation_options.json` expanded at load)

### CI / tests
- [x] Jenkins gate job `arc-engine-ci` (validate → pytest → smoke → archive)
- [x] Unit tests for load, traversal, creation, module merge, option expansion
- [x] Smoke path: creation → traveler → start → lantern_trail → cottage
- [x] Renovate weekly pip updates (`renovate.json`; Monday ET; Cognee/adapter grouped, not automerged)

### Cognee lore
- [x] Story-lore normalize/export (`engine/lore.py`, `scripts/export_world_lore.py`)
- [x] Live ingest/recall into dataset `arc_world_lore` (append-only; shared Falkor stack)
- [x] Offline lore unit tests; Cognee deps in `requirements-cognee.txt` (not CI)

### UI
- [x] Gradio end-to-end UI (`engine/ui.py`: name → creation → forest; `requirements-ui.txt`)

## Next

Prioritized near-term work:

1. **Inventory / take item** — engine state so a character can take/hold items (e.g. journal), not only visit item nodes
2. **Smarter smoke coverage** — keep one golden path; add parametrized or sampled creation branches
3. **Trait-gated choices** — let traveler traits influence available dialogue / branches (needs light world state / conditions)

## Later

- **Forgotten Self** — competing game pitch (nameless wake, gray value probes, earn-your-name, chaos routing, quit→NPC); one future title on multi-game ArcEngine. Design: [forgotten-self.md](forgotten-self.md); plan archive: [forgotten_self_design.plan.md](forgotten_self_design.plan.md). Sleeping on it — do not spin the repo until revisited.
- Conditional / return visits (flags, revisited nodes)
- LLM-assisted node generation
- Agentic NPC behavior
- Second Jenkins “product loop” job (scheduled Cognee ingest / ask; CI stays offline)

## Notes

- CI gates the **engine**, it does not run interactive `main.py` or Gradio
- Prefer new world **modules** over growing a single JSON file
- Prefer appending **creation options** over hand-authoring creation leaf nodes
- Cognee lore: see [cognee-lore.md](cognee-lore.md); live ingest is not part of `arc-engine-ci`
- Gradio UI: see [gradio-ui.md](gradio-ui.md) (`python -m engine.ui`; WSL → `.venv-wsl` via uv)
- Forgotten Self pitch: see [forgotten-self.md](forgotten-self.md); plan archive: [forgotten_self_design.plan.md](forgotten_self_design.plan.md) (Later; not Next)
