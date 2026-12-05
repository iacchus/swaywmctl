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

    #  updated = SwayWMCtl()
    selected = (" background='#ffffffcc' foreground='#333' weight='900'")
    bottom_tooltip = " ".join([f"<span>  {workspace.name}  </span>"
                               if workspace.name != swaywmctl.focused_workspace.name
                               else
                               f"<span{selected}><b>  {swaywmctl.workspace.name}  </b></span>"
                               for workspace in swaywmctl.workspaces if workspace.name])

    show_tooltip(f"top",
                 f"<span foreground='#1793d1'></span>    focusing",
                 f"{direction} workspace, <b>{swaywmctl.workspace}</b>")

    show_tooltip(f"bottom",
                 f"",
                 f"{bottom_tooltip}")



#
@swaywmctl.command(epilog=epilog)
def focus_empty_workspace():
    swaywm_ctl = SwayWMCtl()
    swaywm_ctl.focus_empty_workspace()


@swaywmctl.command(epilog=epilog)
@direction_option
def focus_window(direction):
    swaywm_ctl = SwayWMCtl()
    swaywm_ctl.focus_window(direction=direction)


@swaywmctl.command(epilog=epilog)
@direction_option
@focus_option
def move_window_to_workspace(direction, focus):
    swaywm_ctl = SwayWMCtl()
    swaywm_ctl.move_window_to_workspace(direction=direction, focus=focus)


@swaywmctl.command(epilog=epilog)
@focus_option
def move_window_to_empty_workspace(focus):
    swaywm_ctl = SwayWMCtl()
    #  swaywm_ctl.move_window_to_empty_workspace(focus)
    swaywm_ctl.move_window_to_workspace(direction="empty", focus=focus)




if __name__ == "__main__":
    swaywmctl()

