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

from .misc import show_tooltip

DEBUG = True if os.environ.get("DEBUG") else False


def tooltips(swaywmctl):

    swaywmctl.update_attributes()

    selected = (" background='#ffffffcc' foreground='#333' weight='900'")

    bottom_tooltip = " ".join([f"<span>  {workspace.name}  </span>"
                               if workspace.name != swaywmctl.focused_workspace.name
                               else
                               f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
                               for workspace in swaywmctl.workspaces if workspace.name])

    show_tooltip("top",
                 "<span foreground='#1793d1'></span>    ",
                 f"workspace <b>{swaywmctl.workspace.name}</b>")

    show_tooltip("bottom",
                 "",
                 f"{bottom_tooltip}")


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
    tooltips(swaywmctl)





@swaywmctl.command(epilog=epilog)
def focus_empty_workspace():
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_empty_workspace()

    tooltips(swaywmctl)

@swaywmctl.command(epilog=epilog)
@direction_option
def focus_window(direction):
    swaywmctl = SwayWMCtl()
    swaywmctl.focus_window(direction=direction)

    tooltips(swaywmctl)

@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_workspace(direction, focus):
    swaywmctl = SwayWMCtl()
    swaywmctl.move_window_to_workspace(direction=direction, focus=focus)

    tooltips(swaywmctl)

@swaywmctl.command(epilog=epilog)
@focus_option
def move_window_to_empty_workspace(focus):
    swaywmctl = SwayWMCtl()
    #  swaywmctl.move_window_to_empty_workspace(focus)
    swaywmctl.move_window_to_workspace(direction="empty", focus=focus)

    tooltips(swaywmctl)



if __name__ == "__main__":
    swaywmctl()

