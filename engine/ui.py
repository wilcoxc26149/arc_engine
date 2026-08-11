"""Gradio UI for ArcEngine traveler creation and world traversal."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from engine.world import World, WorldError

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORLD_PATH = ROOT / "world"


def choice_labels(world: World) -> list[str]:
    """Return choice labels for the current node (empty if none / not started)."""
    if world.current is None:
        return []
    return [choice["label"] for choice in world.choices(world.current)]


def format_history(world: World) -> str:
    """Return path history as ``a -> b -> c``, or an em dash if empty."""
    return " -> ".join(world.history) if world.history else "—"


def format_node_view(world: World) -> tuple[str, str, str, str]:
    """Return title, type line, body, and status for the current node."""
    if world.current is None:
        return ("", "", "", "Enter a name to begin.")
    node = world.get(world.current)
    title = str(node.get("title") or world.current)
    node_type = str(node.get("type") or "story")
    body = str(node.get("text") or "")
    labels = choice_labels(world)
    if not labels:
        status = "Path complete — no further choices. Restart to begin again."
    else:
        status = f"Node: {world.current}"
    return (title, f"type: {node_type}", body, status)


def _choice_id_for_label(world: World, label: str | None) -> str:
    if not label:
        raise WorldError("select a choice to continue")
    for choice in world.choices(world.current):
        if choice["label"] == label:
            return choice["id"]
    raise WorldError(f"unknown choice label: {label!r}")


def build_app(world_path: str | Path | None = None):
    """Build the Gradio Blocks app for end-to-end traversal."""
    import gradio as gr

    path = Path(world_path) if world_path is not None else DEFAULT_WORLD_PATH

    def empty_play() -> tuple[Any, ...]:
        return (
            "### ",
            "",
            "",
            gr.update(choices=[], value=None),
            "Name: —\nOrigin: —\nCareer: —\nDefining event: —\nTraits: still forming",
            "—",
            "Enter a name to begin.",
        )

    def render(world: World | None) -> tuple[Any, ...]:
        if world is None or world.current is None:
            return empty_play()
        title, type_line, body, status = format_node_view(world)
        labels = choice_labels(world)
        radio = gr.update(
            choices=labels,
            value=labels[0] if labels else None,
        )
        return (
            f"### {title}",
            type_line,
            body,
            radio,
            world.traveler_sheet(),
            format_history(world),
            status,
        )

    def start(name: str, world: World | None):
        cleaned = (name or "").strip()
        if not cleaned:
            title, type_line, body, radio, sheet, history, status = empty_play()
            return (
                world,
                gr.update(visible=True),
                gr.update(visible=False),
                title,
                type_line,
                body,
                radio,
                sheet,
                history,
                "Enter a name to continue.",
            )
        try:
            next_world = World(path)
            next_world.set_traveler_name(cleaned)
            next_world.step("create_begin")
        except WorldError as exc:
            title, type_line, body, radio, sheet, history, _ = empty_play()
            return (
                world,
                gr.update(visible=True),
                gr.update(visible=False),
                title,
                type_line,
                body,
                radio,
                sheet,
                history,
                f"error: {exc}",
            )
        title, type_line, body, radio, sheet, history, status = render(next_world)
        return (
            next_world,
            gr.update(visible=False),
            gr.update(visible=True),
            title,
            type_line,
            body,
            radio,
            sheet,
            history,
            status,
        )

    def choose(label: str | None, world: World | None):
        if world is None or world.current is None:
            title, type_line, body, radio, sheet, history, status = empty_play()
            return (
                world,
                gr.update(visible=True),
                gr.update(visible=False),
                title,
                type_line,
                body,
                radio,
                sheet,
                history,
                status,
            )
        try:
            target = _choice_id_for_label(world, label)
            world.step(target)
        except WorldError as exc:
            title, type_line, body, radio, sheet, history, _ = render(world)
            return (
                world,
                gr.update(visible=False),
                gr.update(visible=True),
                title,
                type_line,
                body,
                radio,
                sheet,
                history,
                f"error: {exc}",
            )
        title, type_line, body, radio, sheet, history, status = render(world)
        return (
            world,
            gr.update(visible=False),
            gr.update(visible=True),
            title,
            type_line,
            body,
            radio,
            sheet,
            history,
            status,
        )

    def restart(_world: World | None):
        title, type_line, body, radio, sheet, history, status = empty_play()
        return (
            None,
            gr.update(visible=True),
            gr.update(visible=False),
            "",
            title,
            type_line,
            body,
            radio,
            sheet,
            history,
            status,
        )

    with gr.Blocks(title="ArcEngine") as demo:
        gr.Markdown("# ArcEngine")
        gr.Markdown(
            "Create a traveler, then walk the forest path. "
            "Same loop as the CLI harness."
        )
        world_state = gr.State(None)

        with gr.Group(visible=True) as name_panel:
            name_box = gr.Textbox(
                label="What is your name, traveler?",
                placeholder="Traveler name",
                lines=1,
            )
            start_btn = gr.Button("Start", variant="primary")

        with gr.Group(visible=False) as play_panel:
            with gr.Row():
                with gr.Column(scale=3):
                    title_md = gr.Markdown("### ")
                    type_box = gr.Textbox(label="Type", interactive=False)
                    body_box = gr.Textbox(label="Story", lines=8, interactive=False)
                    choice_radio = gr.Radio(label="Choices", choices=[], interactive=True)
                    choose_btn = gr.Button("Choose", variant="primary")
                    restart_btn = gr.Button("Restart")
                with gr.Column(scale=2):
                    sheet_box = gr.Textbox(
                        label="Traveler",
                        lines=6,
                        interactive=False,
                    )
                    history_box = gr.Textbox(
                        label="History",
                        lines=4,
                        interactive=False,
                    )

        status_box = gr.Textbox(label="Status", interactive=False)

        outputs = [
            world_state,
            name_panel,
            play_panel,
            title_md,
            type_box,
            body_box,
            choice_radio,
            sheet_box,
            history_box,
            status_box,
        ]

        start_btn.click(
            start,
            inputs=[name_box, world_state],
            outputs=outputs,
        )
        name_box.submit(
            start,
            inputs=[name_box, world_state],
            outputs=outputs,
        )
        choose_btn.click(
            choose,
            inputs=[choice_radio, world_state],
            outputs=outputs,
        )
        restart_btn.click(
            restart,
            inputs=[world_state],
            outputs=[
                world_state,
                name_panel,
                play_panel,
                name_box,
                title_md,
                type_box,
                body_box,
                choice_radio,
                sheet_box,
                history_box,
                status_box,
            ],
        )

    return demo


def main() -> None:
    """Launch the Gradio app on localhost."""
    app = build_app()
    app.launch(server_name="127.0.0.1")


if __name__ == "__main__":
    main()
