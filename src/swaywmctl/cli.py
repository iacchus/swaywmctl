import asyncio
import os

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
from .misc import show_tooltips



#  def tooltips(swaywmctl):
def tooltips(swaywmctl, top_tooltip, bottom_tooltip):

    #  swaywmctl.update_attributes()

    output_list: list[str] = [swaywmctl.outputs.index(output)
                              for output in swaywmctl.outputs]

    #  selected = (" background='#ffffffcc' foreground='#333' weight='900'")
    #
    #  bottom_tooltip = " ".join(
    #          [f"<span>  {workspace.name}  </span>"
    #          if workspace.name != swaywmctl.focused_workspace.name
    #          else
    #          f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
    #          for workspace in swaywmctl.workspaces if workspace.name])

    #  top_tooltip = ("<span foreground='#1793d1'></span>    workspace"
    #               f"  <b>{swaywmctl.workspace.name}</b>")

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

    #  swaywmctl = SwayWMCtl()

    css = {
            "selected": (" background='#ffffffcc' foreground='#333'"
                         " weight='900'"),
            "output": (" background='#ccffcccc' foreground='#333'"
                       " weight='900'"),
            "workspace": (" background='#333333' foreground='#cccccc'"
                          " weight='900'"),
            "separator": (" background='#333333' foreground='#996666'"
                          " weight='900'"),
           }

    display = list()

    all_workspaces = swaywmctl.all_workspaces.items()
    #  print(all_workspaces)

    for output_name, workspaces in all_workspaces:
        # output_name: str
        # workspaces: list[i3ipc.Con]

        #  print("output_name", output_name)
        #  print("workspaces", workspaces)
        #  display.append((key, "output"))
        display.append(f"<span{css['output']}>{output_name}</span>")

        for workspace in workspaces:
            #  if workspace.name == swaywmctl.focused_workspace.name:


            style = ("selected"
                     if workspace.name == swaywmctl.focused_workspace.name
                     else "workspace")
            #  style = ("workspace"
            #           if value.name != swaywmctl.focused_window.name
            #           else "selected")
            display.append(f"<span{css[style]}> {workspace.name} </span>")

        if output_name != list(swaywmctl.all_workspaces.keys())[-1]:
            display.append(f"<span{css['separator']}> | </span>")


    bottom_tooltip = " ".join(display)
    print(bottom_tooltip)

    #  bottom_tooltip =

    #  bottom_tooltip = " ".join(
    #          [f"<span>  {workspace.name}  </span>"
    #          if workspace.name != swaywmctl.focused_workspace.name
    #          else
    #          f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
    #          for workspace in swaywmctl.workspaces if workspace.name])

    top_tooltip = ("<span foreground='#1793d1'></span>    workspace"
                 f"  <b>{swaywmctl.workspace.name}</b>")

    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_output(direction):
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_output(direction=direction)

    swaywmctl.update_attributes()

    selected = (" background='#ffffffcc' foreground='#333' weight='900'")

    top_tooltip = ("<span foreground='#1793d1'></span>    output"
                 f"  <b>{swaywmctl.output.name}</b>")

    bottom_tooltip = " ".join(
            [f"<span>  {workspace.name}  </span>"
            if workspace.name != swaywmctl.focused_workspace.name
            else
            f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
            for workspace in swaywmctl.workspaces if workspace.name])

    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
def focus_empty_workspace():
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_empty_workspace()

    selected = (" background='#ffffffcc' foreground='#333' weight='900'")

    top_tooltip = ""

    bottom_tooltip = " ".join(
            [f"<span>  {workspace.name}  </span>"
            if workspace.name != swaywmctl.focused_workspace.name
            else
            f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
            for workspace in swaywmctl.workspaces if workspace.name])

    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_window(direction):
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_window(direction=direction)

    swaywmctl.update_attributes()

    selected = (" background='#ffffffcc' foreground='#333' weight='900'")

    top_tooltip = ("<span foreground='#1793d1'></span>    output"
                 f"  <b>{swaywmctl.focused_window.name}</b>")

    bottom_tooltip = " ".join(
            [f"<span>  {workspace.name}  </span>"
            if workspace.name != swaywmctl.focused_workspace.name
            else
            f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
            for workspace in swaywmctl.workspaces if workspace.name])

    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_workspace(direction, focus):
    swaywmctl = SwayWMCtl()
    swaywmctl.move_window_to_workspace(direction=direction, focus=focus)

    selected = (" background='#ffffffcc' foreground='#333' weight='900'")

    top_tooltip = ("<span foreground='#1793d1'></span>    output"
                 f"  <b>{swaywmctl.output.name}</b>")

    bottom_tooltip = " ".join(
            [f"<span>  {workspace.name}  </span>"
            if workspace.name != swaywmctl.focused_workspace.name
            else
            f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
            for workspace in swaywmctl.workspaces if workspace.name])

    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_output(direction, focus):
    swaywmctl = SwayWMCtl()
    swaywmctl.move_window_to_output(direction=direction, focus=focus)

    swaywmctl.update_attributes()

    selected = (" background='#ffffffcc' foreground='#333' weight='900'")

    top_tooltip = ("<span foreground='#1793d1'></span>    output"
                 f"  <b>{swaywmctl.output.name}</b>")

    bottom_tooltip = " ".join(
            [f"<span>  {workspace.name}  </span>"
            if workspace.name != swaywmctl.focused_workspace.name
            else
            f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
            for workspace in swaywmctl.workspaces if workspace.name])

    tooltips(swaywmctl, top_tooltip=top_tooltip, bottom_tooltip=bottom_tooltip)


if __name__ == "__main__":
    swaywmctl()

