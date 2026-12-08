import asyncio

import click

from . import SwayWMCtl
from ._version import __version__
from .misc import (
    make_bottom_tooltip,
    make_tooltip_items,
    show_tooltips_on_screens,
)
from .options import (
    direction_option,
    epilog,
    focus_option,
    main_epilog,
    workspace_direction_option,
    workspace_number_option,
)


def _validate_workspace_args(
    direction: str | None, target_workspace: str | None
) -> None:
    if (direction is None) == (target_workspace is None):
        raise click.UsageError("Specify exactly one of --direction or --number.")


def tooltips(swaywmctl_app: SwayWMCtl, top_tooltip: str, bottom_tooltip: str) -> None:
    screens = [str(idx) for idx in range(len(swaywmctl_app.outputs))]
    asyncio.run(
        show_tooltips_on_screens(
            top_items=top_tooltip,
            bottom_items=bottom_tooltip,
            screens=screens,
            duration="2s",
        )
    )


@click.group(help="Controls SwayWM", epilog=main_epilog)
@click.version_option(version=__version__)
def swaywmctl() -> None:
    pass


@swaywmctl.command(epilog=epilog)
@workspace_direction_option
@workspace_number_option
def focus_workspace(direction: str | None, target_workspace: str | None) -> None:
    _validate_workspace_args(direction, target_workspace)

    ctl = SwayWMCtl()
    ctl.focus_workspace(direction=direction, target=target_workspace)
    ctl.update_attributes()

    ws_name = ctl.workspace.name if ctl.workspace else ""
    bottom_tooltip = make_bottom_tooltip(ctl)
    top_tooltip = make_tooltip_items("", "workspace", ws_name)
    tooltips(ctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_output(direction: str) -> None:
    ctl = SwayWMCtl()
    ctl.focus_output(direction=direction)
    ctl.update_attributes()

    output_name = ctl.output.name if ctl.output else ""
    top_tooltip = make_tooltip_items("", "output", output_name)
    bottom_tooltip = make_bottom_tooltip(ctl)
    tooltips(ctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
def focus_empty_workspace() -> None:
    ctl = SwayWMCtl()
    ctl.focus_empty_workspace()
    ctl.update_attributes()

    ws_name = ctl.workspace.name if ctl.workspace else "empty"
    top_tooltip = make_tooltip_items("", "workspace", ws_name)
    bottom_tooltip = make_bottom_tooltip(ctl)
    tooltips(ctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_window(direction: str) -> None:
    ctl = SwayWMCtl()
    ctl.focus_window(direction=direction)
    ctl.update_attributes()

    win_name = ctl.focused_window.name if ctl.focused_window else ""
    top_tooltip = make_tooltip_items("", "window", win_name or "")
    bottom_tooltip = make_bottom_tooltip(ctl)
    tooltips(ctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@workspace_direction_option
@workspace_number_option
@focus_option
def move_window_to_workspace(
    direction: str | None,
    target_workspace: str | None,
    focus: bool,
) -> None:
    _validate_workspace_args(direction, target_workspace)

    ctl = SwayWMCtl()
    ctl.move_window_to_workspace(
        direction=direction,
        focus=focus,
        target=target_workspace,
    )
    ctl.update_attributes()

    ws_name = ctl.workspace.name if ctl.workspace else ""
    top_tooltip = make_tooltip_items("", "workspace", ws_name)
    bottom_tooltip = make_bottom_tooltip(ctl)
    tooltips(ctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_output(direction: str, focus: bool) -> None:
    ctl = SwayWMCtl()
    ctl.move_window_to_output(direction=direction, focus=focus)
    ctl.update_attributes()

    output_name = ctl.output.name if ctl.output else ""
    top_tooltip = make_tooltip_items("", "output", output_name)
    bottom_tooltip = make_bottom_tooltip(ctl)
    tooltips(ctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


if __name__ == "__main__":
    swaywmctl()
