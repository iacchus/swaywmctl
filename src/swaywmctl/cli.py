import asyncio
import json
#  import os

import click

from ._version import __version__

from .options import (
        direction_option,
        focus_option,
        main_epilog,
        epilog,
        )


from . import SwayWMCtl

#  from typing import TYPE_CHECKING
#
#  if TYPE_CHECKING:
#      from i3ipc import Con

#  from .misc import show_tooltip
from .misc import (
    make_tooltip_items,
    make_bottom_tooltip,
    show_tooltips,
)


#  def make_bottom_tooltip(swaywmctl):
#
#      swaywmctl.update_attributes()
#
#      css = {
#              "selected": (" background='#ffffffcc' foreground='#333'"
#                           " weight='900'"),
#              "output": (" foreground='#cccccc'"
#                         " weight='300'"),
#              "output_active": (" background='#ccffcccc' foreground='#333'"
#                         " weight='900'"),
#              "workspace": (" foreground='#cccccc'"
#                            " weight='600'"),
#              "separator": (" foreground='#666666'"
#                            " weight='300'"),
#            }
#
#      display = list()
#
#      all_workspaces = swaywmctl.all_workspaces.items()
#
#      for output_name, workspaces in all_workspaces:
#          # output_name: str
#          # workspaces: list[i3ipc.Con]
#
#          output_style = ("output" if output_name != swaywmctl.output.name
#                          else "output_active")
#
#          display.append(f"<span{css[output_style]}> {output_name} </span>")
#
#          for workspace in workspaces:
#
#              style = ("selected"
#                       if workspace.name == swaywmctl.focused_workspace.name
#                       else "workspace")
#              display.append(f"<span{css[style]}> {workspace.name} </span>")
#
#          if output_name != list(swaywmctl.all_workspaces.keys())[-1]:
#              display.append(f"<span{css['separator']}> | </span>")
#
#      return "  ".join(display)


#  def make_bottom_tooltip(swaywmctl):
#      swaywmctl.update_attributes()
#
#      items = []
#      all_workspaces = list(swaywmctl.all_workspaces.items())
#
#      for i, (output_name, workspaces) in enumerate(all_workspaces):
#          output_class = (
#              "output_active"
#              if output_name == swaywmctl.output.name
#              else "output"
#          )
#          items.append({"text": output_name, "class": output_class})
#
#          for workspace in workspaces:
#              ws_class = (
#                  "selected"
#                  if workspace.name == swaywmctl.focused_workspace.name
#                  else "workspace"
#              )
#              items.append({"text": workspace.name, "class": ws_class})
#
#          if i < len(all_workspaces) - 1:
#              items.append({"text": "|", "class": "separator"})
#
#      return json.dumps(items)


def tooltips(swaywmctl, top_tooltip, bottom_tooltip):

    output_list: list[str] = [swaywmctl.outputs.index(output)
                              for output in swaywmctl.outputs]

    duration = "2s"
    for screen in output_list:
        asyncio.run(show_tooltips(top_tooltip, bottom_tooltip, screen=f"{screen}",
                                  duration=duration))


@click.group(help="Controls SwayWM" , epilog=main_epilog)
@click.version_option(version=__version__)
def swaywmctl():
    pass


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_workspace(direction):
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_workspace(direction=direction)

    swaywmctl.update_attributes()

    bottom_tooltip = make_bottom_tooltip(swaywmctl=swaywmctl)
    top_tooltip = make_tooltip_items("", "workspace", swaywmctl.workspace.name)
    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_output(direction):
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_output(direction=direction)

    swaywmctl.update_attributes()

    top_tooltip = make_tooltip_items("", "output", swaywmctl.output.name)
    bottom_tooltip = make_bottom_tooltip(swaywmctl=swaywmctl)
    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
def focus_empty_workspace():
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_empty_workspace()

    top_tooltip = make_tooltip_items("", "workspace", "empty")
    bottom_tooltip = make_bottom_tooltip(swaywmctl=swaywmctl)
    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_window(direction):
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_window(direction=direction)

    swaywmctl.update_attributes()

    top_tooltip = make_tooltip_items("", "window", swaywmctl.focused_window.name)
    bottom_tooltip = make_bottom_tooltip(swaywmctl=swaywmctl)
    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_workspace(direction, focus):
    swaywmctl = SwayWMCtl()
    swaywmctl.move_window_to_workspace(direction=direction, focus=focus)

    top_tooltip = make_tooltip_items("", "workspace", swaywmctl.workspace.name)
    bottom_tooltip = make_bottom_tooltip(swaywmctl=swaywmctl)
    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_output(direction, focus):
    swaywmctl = SwayWMCtl()
    swaywmctl.move_window_to_output(direction=direction, focus=focus)

    swaywmctl.update_attributes()

    top_tooltip = make_tooltip_items("", "output", swaywmctl.output.name)
    bottom_tooltip = make_bottom_tooltip(swaywmctl=swaywmctl)
    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


if __name__ == "__main__":
    swaywmctl()

