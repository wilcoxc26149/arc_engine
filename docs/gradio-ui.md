# Gradio UI

Browser end-to-end loop for ArcEngine: name a traveler, walk creation, then explore the forest — same graph path as [`main.py`](../main.py).

## Split

| Path | In CI? | Purpose |
|------|--------|---------|
| `engine/world.py` + CLI (`main.py`) | Engine covered by validate / pytest / smoke | Core traversal API |
| `engine/ui.py` + `requirements-ui.txt` | No | Local Gradio demo |

`arc-engine-ci` stays offline and does **not** install Gradio or launch the UI.

## What it does

1. **Start** — enter a name → `World.set_traveler_name` → `step("create_begin")`
2. **Choose** — radio of current choice labels → map label → node id → `World.step`
3. **Sidebar** — live `traveler_sheet()` and history (`a -> b -> c`)
4. **Restart** — drop session `World` and return to the name screen

When a node has no choices, status shows path complete; Restart remains available.

UI logic stays thin: creation stamping and finalize still live only in `World.step`.

## Setup (Windows)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-ui.txt
python -m engine.ui
```

Opens on `http://127.0.0.1:7860`.

## Setup (WSL)

The Windows `.venv` (`Scripts/`) will not drive Linux pip. Use **uv** for a native env:

```bash
uv venv .venv-wsl --python 3.12
uv pip install -r requirements.txt -r requirements-ui.txt --python .venv-wsl
source .venv-wsl/bin/activate
python -m engine.ui
```

Do not use `uv sync` here — this repo has no `pyproject.toml` yet; install from the requirements files.

`.venv-wsl/` is gitignored (alongside `.venv/`).

## API surface

- `build_app(world_path=...)` — returns a Gradio `Blocks` app (default world: repo `world/`)
- Pure helpers (importable without Gradio): `choice_labels`, `format_history`, `format_node_view`
- `python -m engine.ui` — launch on `127.0.0.1`

## Out of scope (for now)

- Cognee lore ask panel
- Inventory / trait-gated choices
- Jenkins Gradio job
