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
- A Python loader and world graph API (`arcengine/`)
- A Gradio-based prototype UI (`main.py`)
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

pip install -r requirements.txt

### 2. Run the prototype UI

python main

### 3. Explore the world
The Gradio interface will load the `start` node and allow you to navigate through 
the branching story.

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

## Developer Notes

- All world data lives in `world/world.json`
- The loader (`arcengine/loader.py`) handles validation and access
- The world graph API (`arcengine/world.py`) provides convenience methods
- The UI (`arcengine/ui.py`) is a minimal Gradio prototype
- `main.py` launches the app

ArcEngine is designed to be extended. Add new nodes, characters, and arcs by 
editing the world JSON file or by building tools that generate nodes programmatically.

---

## License
MIT (or whatever you choose)
