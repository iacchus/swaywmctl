import os
#  import sys

import i3ipc

from .misc import show_tooltip

from .functions import (
    _sorted_workspaces,
    get_outputs,
    get_workspaces_in_output,
    get_all_workspaces,
    get_windows,
    get_focused_output,
    get_focused_workspace,
    get_focused_window,
    get_workspace_children_count,
)

from .functions import (
        focus_workspace,
        focus_window,
        focus_empty_workspace,
        move_window_to_workspace,
        move_window_to_empty_workspace,
        )

#  from .misc import (
#          resolve_options
#          )

#  from .defaults import (
#      BASE_DEFAULTS,
#  )

SCRATCHPAD_NAME = "__i3_scratch"
SCRATCHPAD_NAME2 = "scratchpad"
I3SIGNATURE = "__i3"

class SwayWMCtl:

    #  direction: str | None # prev / next
    #  focus: bool | None


    def __init__(self):

        #  self.direction = direction
        #  self.focus = focus

        swaysock = os.environ['SWAYSOCK']

        #  resolved = resolve_options(
        #           direction=direction,
        #       )

        #  for key, value in resolved.items():
            #  setattr(self, key, value)

        if not swaysock:
            swaysock = os.environ['SWAYSOCK']

        self.swaywm = i3ipc.Connection(socket_path=swaysock)

        self.root = self.swaywm.get_tree()
        self.output = get_focused_output(self.root)
        self.workspace = get_focused_workspace(self.root)
        self.window = get_focused_window(self.root)
        self.workspace_children_count = \
                get_workspace_children_count(self.workspace)
        self.outputs = get_outputs(self.root)

        unsorted_workspaces = get_workspaces_in_output(self.output)
        self.workspaces =  _sorted_workspaces(unsorted_workspaces)
        self.descendants = self.root.descendants()

        self.all_workspaces = get_all_workspaces(root=self.root)

        self.focused_window = self.root.find_focused()
        self.focused_workspace = self.focused_window.workspace()
        self.workspace_name = int(self.focused_workspace.name)

    def focus_workspace(self, direction):

        to_workspace = focus_workspace(
                        direction=direction,
                        workspaces=self.workspaces,
                        workspace=self.workspace,
                        )

        self.swaywm.command(f"workspace number {to_workspace}")
        #  import time
        #  time.sleep(4)

        root = self.swaywm.get_tree()
        output = get_focused_output(root)
        unsorted_workspaces = get_workspaces_in_output(output)
        workspaces =  _sorted_workspaces(unsorted_workspaces)
        focused_workspace = get_focused_workspace(root)

        #  selected = (" background='#ffffffcc' foreground='#333' weight='900'")
        #  bottom_tooltip = " ".join([f"<span>  {workspace.name}  </span>" if workspace.name != focused_workspace.name
        #                             else
        #                             f"<span{selected}><b>  {workspace.name}  </b></span>"
        #                             for workspace in workspaces if workspace.name])
        #
        #  show_tooltip(f"top",
        #               f"<span foreground='#1793d1'></span>    focusing",
        #               f"{direction} workspace, <b>{to_workspace}</b>")
        #
        #  show_tooltip(f"bottom",
        #               f"",
        #               f"{bottom_tooltip}")


    def focus_window(self, direction):

        focus_to_id, focus_to_title = focus_window(direction,
                     self.focused_window,
                     self.descendants)

        command = (f"[con_id={focus_to_id}] focus")
        self.swaywm.command(command)

        show_tooltip("top",
                     f"<span foreground='#1793d1'></span>    focusing",
                     f"{direction} window, <b>{focus_to_title}</b>")


    def focus_empty_workspace(self):

        empty_workspace = focus_empty_workspace(workspaces=self.workspaces)

        command = (f"workspace number {empty_workspace}")
        self.swaywm.command(command)

        show_tooltip("top",
                     "f<span foreground='#1793d1'></span>    focusing",
                     f"next empty workspace, <b>{empty_workspace}</b>")


    def move_window_to_workspace(self, direction, focus):

        to_workspace = move_window_to_workspace(direction=direction,
                                                workspaces=self.workspaces,
                                                workspace=self.workspace)

        if focus:
            command = (f"move container to workspace number {to_workspace}, "
                       f"workspace number {to_workspace}")
        else:
            command = (f"move container to workspace number {to_workspace}")

        self.swaywm.command(command)

        show_tooltip("top",
                     f"<span foreground='#1793d1'></span>    moving window",
                     f"to {direction} workspace, <b>{to_workspace}</b>")


    def move_window_to_empty_workspace_focus(self):

        to_workspace = move_window_to_workspace(direction="empty",
                                                workspaces=self.workspaces,
                                                workspace=None)

        self.swaywm.command(f"move container to workspace number "
                            f"{to_workspace}, workspace number {to_workspace}")

        show_tooltip("top",
                     f"<span foreground='#1793d1'></span>    moving window",
                     f"to next empty workspace, <b>{to_workspace}</b>")

    def move_window_to_empty_workspace_no_focus(self):

        to_workspace = move_window_to_workspace(direction="empty",
                                                workspaces=self.workspaces,
                                                workspace=None)

        self.swaywm.command(f"move container to workspace number {to_workspace}")

        show_tooltip("top",
                     f"<span foreground='#1793d1'></span>    moving window",
                     f"to next empty workspace, <b>{to_workspace}</b>")

    def move_window_to_empty_workspace(self, focus):

        to_workspace = move_window_to_workspace(direction="empty",
                                                workspaces=self.workspaces,
                                                workspace=None)

        if focus:
            command = (f"move container to workspace number {to_workspace}, "
                       f"workspace number {to_workspace}")
        else:
            command = (f"move container to workspace number {to_workspace}")

        self.swaywm.command(command)

        show_tooltip("top",
                     f"<span foreground='#1793d1'></span>    moving window",
                     f"to next empty workspace, <b>{to_workspace}</b>")

    def generate_attribute_dict(self):

        self.attribute_dict = { key: getattr(self, key) for key in BASE_DEFAULTS }

        return self.attribute_dict


    def update_attributes(self):

        self.root = self.swaywm.get_tree()
        self.output = get_focused_output(self.root)
        self.workspace = get_focused_workspace(self.root)
        self.window = get_focused_window(self.root)
        self.workspace_children_count = \
                get_workspace_children_count(self.workspace)
        self.outputs = get_outputs(self.root)

        unsorted_workspaces = get_workspaces_in_output(self.output)
        self.workspaces =  _sorted_workspaces(unsorted_workspaces)
        self.descendants = self.root.descendants()

        self.all_workspaces = get_all_workspaces(root=self.root)

        self.focused_window = self.root.find_focused()
        self.focused_workspace = self.focused_window.workspace()
        self.workspace_name = int(self.focused_workspace.name)
