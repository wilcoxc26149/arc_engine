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
- A world graph schema (`world/world.json`)
- A Python loader and world graph API (`engine/`)
- A CLI harness for traversal (`main.py`)
- A Gradio UI stub (`engine/ui.py`) reserved for a later phase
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

Nodes contain:
- `type` — story | character | location | event
- `title` — display name
- `text` — main body content
- `attributes` — optional structured metadata
- `hooks` — optional narrative prompts
- `choices` — branching options leading to other nodes

### Branching
Each node may contain zero or more choices. A choice links to another node by ID.
This creates a directed graph that users can traverse.

### Characters
Characters are first-class nodes. They can be created manually or through a 
Traveler-style character creation flow. Characters can participate in story arcs 
just like any other node.

### Extensibility
ArcEngine is designed to support future layers:
- LLM-assisted node generation
- Cognee ingestion and recall
- Agentic NPC behavior
- World-state evolution
- Social narrative feeds

The core JSON schema is stable and future-proof.

---

## Quickstart

### 1. Install dependencies

```
pip install -r requirements.txt
```

(Currently stdlib-only; no third-party packages required.)

### 2. Run the CLI harness

```
python main.py
```

### 3. Explore the world
The CLI loads the `start` node, prints its text and choices, and lets you walk
the branching story. History is printed when the path ends or you quit.

---

## World Graph Specification

Each world file must contain:

{
"nodes": {
"node_id": {
"type": "story | character | location | event",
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

- [Jenkins — suggested usage](docs/jenkins.md) — CI gate for the core (not a story runner)

## Developer Notes

- All world data lives in `world/world.json`
- The loader (`engine/loader.py`) handles validation and load-time checks
- The schema (`engine/schema.py`) validates and normalizes nodes
- The world graph API (`engine/world.py`) provides `get` / `choices` / `step` / history
- The UI (`engine/ui.py`) is reserved for a future Gradio prototype
- `main.py` launches the CLI traversal harness

ArcEngine is designed to be extended. Add new nodes, characters, and arcs by 
editing the world JSON file or by building tools that generate nodes programmatically.

---

## License
MIT (or whatever you choose)
