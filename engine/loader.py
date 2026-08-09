"""Load and validate ArcEngine world JSON files."""

from __future__ import annotations

import json
from pathlib import Path

from engine.creation import CreationExpandError, expand_creation_options
from engine.schema import SchemaError, validate


class LoadError(ValueError):
    """Raised when a world file cannot be loaded or fails validation."""


def load_world(path: str | Path) -> dict[str, dict]:
    """Load a world file or directory and return a validated nodes dict.

    ``path`` may be:

    - a JSON file with top-level ``nodes`` (single module)
    - a JSON manifest with top-level ``includes`` (relative module paths)
    - a directory containing ``world.json`` (manifest or single file)

    Modules may set ``creation_options`` to a relative JSON file or an inline
    object; option tables are expanded into leaf nodes before merge.

    Modules are merged in include order. Duplicate node IDs raise ``LoadError``.
    After merge, every choice target must resolve to an existing node ID.
    """
    world_path = _resolve_world_path(path)
    raw = _read_json_object(world_path)
    nodes_raw = _collect_nodes(raw, base_dir=world_path.parent, source=world_path)
    return _validate_nodes(nodes_raw)


def _resolve_world_path(path: str | Path) -> Path:
    world_path = Path(path)
    if world_path.is_dir():
        candidate = world_path / "world.json"
        if not candidate.is_file():
            raise LoadError(f"world directory missing world.json: {world_path}")
        return candidate
    if not world_path.is_file():
        raise LoadError(f"world file not found: {world_path}")
    return world_path


def _read_json_object(path: Path) -> dict:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise LoadError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise LoadError(f"world file must contain a JSON object: {path}")
    return raw


def _load_module_nodes(module_path: Path) -> dict[str, dict]:
    module_raw = _read_json_object(module_path)
    if "includes" in module_raw:
        raise LoadError(f"nested manifests are not supported: {module_path}")
    if "nodes" not in module_raw:
        raise LoadError(f"world module missing top-level 'nodes': {module_path}")
    module_nodes = module_raw["nodes"]
    if not isinstance(module_nodes, dict):
        raise LoadError(f"'nodes' must be an object in {module_path}")

    if "creation_options" in module_raw:
        options = _resolve_creation_options(
            module_raw["creation_options"],
            base_dir=module_path.parent,
            source=module_path,
        )
        try:
            module_nodes = expand_creation_options(
                module_nodes,
                options,
                source=str(module_path),
            )
        except CreationExpandError as exc:
            raise LoadError(str(exc)) from exc

    return module_nodes


def _resolve_creation_options(
    spec: object,
    *,
    base_dir: Path,
    source: Path,
) -> dict:
    if isinstance(spec, dict):
        return spec
    if not isinstance(spec, str) or not spec:
        raise LoadError(
            f"'creation_options' must be an object or relative path in {source}"
        )
    options_path = (base_dir / spec).resolve()
    try:
        options_path.relative_to(base_dir.resolve())
    except ValueError as exc:
        raise LoadError(
            f"creation_options path escapes world directory: {spec!r}"
        ) from exc
    if not options_path.is_file():
        raise LoadError(f"creation_options file not found: {options_path}")
    return _read_json_object(options_path)


def _collect_nodes(
    raw: dict,
    *,
    base_dir: Path,
    source: Path,
) -> dict[str, dict]:
    has_nodes = "nodes" in raw
    has_includes = "includes" in raw

    if has_nodes and has_includes:
        raise LoadError(
            f"{source} cannot define both 'includes' and 'nodes'; "
            "use a manifest or a single module file"
        )
    if not has_nodes and not has_includes:
        raise LoadError(
            f"{source} missing top-level 'nodes' or 'includes' key"
        )

    if has_includes:
        includes = raw["includes"]
        if not isinstance(includes, list) or not includes:
            raise LoadError(f"'includes' must be a non-empty list in {source}")
        merged: dict[str, dict] = {}
        for entry in includes:
            if not isinstance(entry, str) or not entry:
                raise LoadError(f"include paths must be non-empty strings in {source}")
            module_path = (base_dir / entry).resolve()
            try:
                module_path.relative_to(base_dir.resolve())
            except ValueError as exc:
                raise LoadError(
                    f"include path escapes world directory: {entry!r}"
                ) from exc
            module_nodes = _load_module_nodes(module_path)
            for node_id, node in module_nodes.items():
                if not isinstance(node_id, str) or not node_id:
                    raise LoadError(
                        f"node IDs must be non-empty strings in {module_path}"
                    )
                if node_id in merged:
                    raise LoadError(
                        f"duplicate node id {node_id!r} while loading {module_path}"
                    )
                merged[node_id] = node
        return merged

    # Single-file module (tests, or standalone world).
    if "creation_options" in raw:
        options = _resolve_creation_options(
            raw["creation_options"],
            base_dir=base_dir,
            source=source,
        )
        try:
            return expand_creation_options(
                raw["nodes"],
                options,
                source=str(source),
            )
        except CreationExpandError as exc:
            raise LoadError(str(exc)) from exc

    nodes = raw["nodes"]
    if not isinstance(nodes, dict):
        raise LoadError(f"'nodes' must be an object mapping node IDs to nodes: {source}")
    return nodes


def _validate_nodes(nodes_raw: dict[str, dict]) -> dict[str, dict]:
    nodes: dict[str, dict] = {}
    for node_id, node in nodes_raw.items():
        if not isinstance(node_id, str) or not node_id:
            raise LoadError("node IDs must be non-empty strings")
        try:
            nodes[node_id] = validate(node, node_id=node_id)
        except SchemaError as exc:
            raise LoadError(str(exc)) from exc

    for node_id, node in nodes.items():
        for choice in node["choices"]:
            target = choice["id"]
            if target not in nodes:
                raise LoadError(
                    f"node {node_id!r} has choice targeting missing node {target!r}"
                )

    return nodes
