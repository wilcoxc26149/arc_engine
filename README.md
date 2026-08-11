# ArcEngine

ArcEngine is a lightweight narrative world engine designed for branching stories, 
character creation, and interactive fiction. It provides a simple JSON-based world 
graph format and a minimal Python/Gradio interface for exploring story arcs.

ArcEngine is built to be:
- Minimal
- Extensible
- Graph-driven
- Character-centric
- Future-ready for agentic AI systems

This repository contains:
- Modular world graph data (`world/`, merged via `world/world.json`)
- A Python loader and world graph API (`engine/`)
- A CLI harness for traversal (`main.py`)
- A Gradio UI for end-to-end creation and traversal (`engine/ui.py`)
- Tools for expanding the world with characters, arcs, and branching choices

ArcEngine is intentionally simple. It is designed to grow organically as your world 
expands and as future features (LLM generation, Cognee ingestion, agentic NPCs) 
become necessary.

---

## Core Concepts

### World Graph
ArcEngine worlds are defined as a graph of nodes. Each node represents:
- A story moment
- A character
- A location
- An event
- An item

Nodes contain:
- `type` — story | character | location | event | item
- `title` — display name
- `text` — main body content
- `attributes` — optional structured metadata
- `hooks` — optional narrative prompts
- `choices` — branching options leading to other nodes

### Branching
Each node may contain zero or more choices. A choice links to another node by ID.
This creates a directed graph that users can traverse.

### Characters
Characters are first-class nodes. The player traveler is built through a
graph-driven creation flow (`create_begin` → origin → career → event → traits).
Creation nodes may set `attributes.creation` fields; `create_ready` sets
`finalize_traveler` to write the assembled `traveler` character. Option lists
(origin, career, event, traits) live in `world/creation_options.json` and are
expanded into leaf nodes at load time. NPCs such as
Mira remain authored under `world/characters/`.

### World modules
World data is split across JSON modules listed in `world/world.json` (`includes`).
The loader merges modules, rejects duplicate IDs, then validates choice targets.
See [world/README.md](world/README.md).

### Extensibility
ArcEngine is designed to support future layers:
- LLM-assisted node generation
- Cognee ingestion and recall — see [docs/cognee-lore.md](docs/cognee-lore.md)
- Agentic NPC behavior
- World-state evolution
- Social narrative feeds

The core JSON schema is stable and future-proof.

Story lore can be exported offline (`scripts/export_world_lore.py`) or ingested
into Cognee dataset `arc_world_lore` (`scripts/ingest_world_lore.py` /
`scripts/ask_lore.py`) against the shared Falkor stack.

---

## Quickstart

### 1. Install dependencies

```
pip install -r requirements.txt
```

(`requirements.txt` is pytest-only for offline CI. The engine itself is stdlib.)

### 2. Run the CLI harness

```
python main.py
```

### 3. Or run the Gradio UI

```
pip install -r requirements-ui.txt
python -m engine.ui
```

On WSL, the Windows `.venv` will not work — use uv for a Linux env (details in
[docs/gradio-ui.md](docs/gradio-ui.md)):

```
uv venv .venv-wsl --python 3.12
uv pip install -r requirements.txt -r requirements-ui.txt --python .venv-wsl
source .venv-wsl/bin/activate
python -m engine.ui
```

Opens on `http://127.0.0.1:7860` — same loop as the CLI (name → creation → forest).

### 4. Create a traveler, then explore
The CLI and UI start at `create_begin`: you name yourself, then choose origin, career,
defining event, and traits. Those choices stamp a `traveler` character node.
From there you enter the forest at `start` and walk the branching story.
History (and your traveler sheet) print when the path ends or you quit.

---

## World Graph Specification

Module files contain a top-level ``nodes`` object. The manifest (`world/world.json`)
lists modules to merge:

```
{
  "includes": ["creation.json", "forest.json", "characters/mira.json"]
}
```

Each node must contain:

{
"nodes": {
"node_id": {
"type": "story | character | location | event | item",
"title": "Human-readable title",
"text": "Main body text for display",

"attributes": {
"origin": "Optional string",
"career": "Optional string",
"defining_event": "Optional string",
"traits": ["optional", "list", "of", "strings"]
},

"hooks": [
"Optional list of narrative hooks"
],

"choices": [
{
"id": "target_node_id",
"label": "Text shown on the button"
}
]
}
}
}

This schema is intentionally minimal and easy to load into Python.

---

## Docs

- [Status — done / next / later](docs/status.md) — living checklist for this project
- [Jenkins — suggested usage](docs/jenkins.md) — CI gate for the core (not a story runner)
- [Gradio UI](docs/gradio-ui.md) — browser end-to-end loop (Windows + WSL/uv)
- [Cognee world lore](docs/cognee-lore.md) — export / ingest / ask against `arc_world_lore`

## Developer Notes

- World data lives under `world/` as modules merged by `world/world.json`
- Traveler option lists live in `world/creation_options.json` (expanded at load)
- The loader (`engine/loader.py`) merges modules, expands creation options, validates, and checks links
- The schema (`engine/schema.py`) validates and normalizes nodes
- The world graph API (`engine/world.py`) provides `get` / `choices` / `step` / history
- The UI (`engine/ui.py`) is a Gradio app — see [docs/gradio-ui.md](docs/gradio-ui.md)
- `main.py` launches the CLI traversal harness; `python -m engine.ui` launches the browser UI

ArcEngine is designed to be extended. Add new nodes, characters, and arcs by 
editing the world JSON file or by building tools that generate nodes programmatically.

---

## License
MIT (or whatever you choose)
