"""CLI harness for ArcEngine world traversal."""

from __future__ import annotations

import sys
from pathlib import Path

from engine.world import World, WorldError


def _world_path() -> Path:
    return Path(__file__).resolve().parent / "world"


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


def _prompt_name(world: World) -> None:
    while True:
        raw = input("What is your name, traveler? ").strip()
        if not raw:
            print("Enter a name to continue.")
            continue
        try:
            world.set_traveler_name(raw)
        except WorldError as exc:
            print(f"error: {exc}")
            continue
        return


def main() -> int:
    world = World(_world_path())
    _prompt_name(world)

    try:
        node = world.step("create_begin")
    except WorldError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    _print_node("create_begin", node)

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

        if target == "create_ready":
            print()
            print("Your traveler")
            print("-" * 40)
            print(world.traveler_sheet())

    print()
    print("History:", " -> ".join(world.history))
    if world.traveler.get("origin"):
        print()
        print("Traveler:", world.traveler.get("name", "Traveler"))
        print(world.traveler_sheet())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
