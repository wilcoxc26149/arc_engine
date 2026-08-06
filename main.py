"""CLI harness for ArcEngine world traversal."""

from __future__ import annotations

import sys
from pathlib import Path

from engine.world import World, WorldError


def _world_path() -> Path:
    return Path(__file__).resolve().parent / "world" / "world.json"


def _print_node(node_id: str, node: dict) -> None:
    print()
    print(f"[{node_id}] {node['title']}")
    print("-" * 40)
    print(node["text"])
    print()
    choices = node["choices"]
    if not choices:
        print("(no further choices)")
        return
    print("Choices:")
    for i, choice in enumerate(choices, start=1):
        print(f"  {i}. {choice['label']}")


def main() -> int:
    world = World(_world_path())
    try:
        node = world.step("start")
    except WorldError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    _print_node("start", node)

    while True:
        choices = world.choices(world.current)
        if not choices:
            break

        print()
        raw = input("Select a choice number (q to quit): ").strip().lower()
        if raw in {"q", "quit", "exit"}:
            break

        try:
            index = int(raw)
        except ValueError:
            print("Enter a number or q to quit.")
            continue

        if index < 1 or index > len(choices):
            print(f"Choose between 1 and {len(choices)}.")
            continue

        target = choices[index - 1]["id"]
        try:
            node = world.step(target)
        except WorldError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        _print_node(target, node)

    print()
    print("History:", " -> ".join(world.history))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
