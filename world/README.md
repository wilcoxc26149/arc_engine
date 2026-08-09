# ArcEngine World Data

This directory contains the world graph used by ArcEngine, split into modules
and merged at load time.

## Layout

| File | Role |
|------|------|
| `world.json` | Manifest (`includes` list) — load order for modules |
| `creation.json` | Creation hubs + `traveler` placeholder |
| `creation_options.json` | Data-driven origin/career/event/trait options |
| `forest.json` | Crossroads, trails, cottage |
| `characters/mira.json` | Mira and related item/event nodes |

## Editing the World

1. Add or edit nodes in the module that owns that story area.
2. For traveler creation **options**, edit `creation_options.json` (not one node per choice).
3. Keep node IDs unique across **all** modules (duplicates fail at load).
4. Choice targets may point across modules; validation runs after merge.
5. Register new module files in `world.json` `includes`.

Each node must follow the ArcEngine world graph specification.

## Traveler creation options

`creation.json` keeps hubs (`create_begin`, `create_career`, …). At load time the
loader expands `creation_options.json` into leaf nodes named
`{prefix}_{option.id}` (for example `create_origin_forest`) and fills each hub's
choices. Add a new origin/career/trait by appending an option object — no hub
rewiring required.

## Recommended Workflow

1. Create characters (or traveler creation options) first
2. Add story arcs that connect characters
3. Add locations, events, and items as needed
4. Link nodes with choices
5. Run `python scripts/validate_world.py` and the CLI / smoke path

ArcEngine worlds grow organically. Prefer a new module over growing one file
without bound.
