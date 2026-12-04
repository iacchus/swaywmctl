import os
#  import sys

import i3ipc

from .misc import show_tooltip

from .functions import get_next_empty_workspace, get_workspaces_in_output

from .functions import (
    get_outputs,
    get_workspaces,
    get_windows,
    get_focused_output,
    get_focused_workspace,
    get_focused_window,
    get_workspace_children_number,

    workspace_is_last,
    workspace_is_first,
    workspace_has_children,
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
        self.workspace_children = get_workspace_children_number(self.workspace)
        self.outputs = get_outputs(self.root)

        self.workspaces = get_workspaces_in_output(self.output)

        unsorted_workspaces = get_workspaces_in_output(self.output)
        self.workspaces = sorted(
            unsorted_workspaces,
            key=lambda w: int(w.name) if w.name and w.name.isdigit() else 0,
        )
        self.descendants = self.root.descendants()

        self.existing_workspaces = [int(workspace.name) for workspace
                                        in self.descendants
                                        if workspace.type == "workspace"
                                        and workspace.name != SCRATCHPAD_NAME
                                        and workspace.name != SCRATCHPAD_NAME2
                                    ]

        self.existing_workspaces.sort()

        self.focused_window = self.root.find_focused()
        self.focused_workspace = self.focused_window.workspace()
        self.workspace_name = int(self.focused_workspace.name)
        self.num_of_containers_in_focused_workspace = len(self.focused_workspace.descendants())

        self.empty_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)

    def focus_workspace(self, direction):
        workspace = self.workspace
        workspaces = self.workspaces
        workspaces_names = [int(workspace.name) for workspace in self.workspaces]

        print(workspace.name)
        print(*[ws.name for ws in workspaces])

        if direction == "next":

            show_tooltip(", ".join([node.name for node in self.workspace.descendants()]))

            if workspace_is_last(workspace, workspaces) \
                    and workspace_has_children(workspace):
                to_workspace = int(workspaces[-1].name) + 1
            elif workspace_is_last(workspace, workspaces) \
                    and not workspace_has_children(workspace):
                to_workspace = workspaces[0].name
            else:
                to_index = workspaces_names.index(int(workspace.name)) + 1
                to_workspace = workspaces_names[to_index]
        elif direction in ("prev", "previous"):
            if workspace_is_first(workspace, workspaces):
                #create an empty one at workspaces[-1]+1
                to_workspace = int(workspaces[-1].name) + 1
            else:
                to_index = workspaces_names.index(int(workspace.name)) - 1
                to_workspace = workspaces_names[to_index]
        elif direction == "empty":
            to_workspace = self.empty_workspace

        self.swaywm.command(f"workspace number {to_workspace}")

        #  show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} workspace, <b>{to_workspace}</b>")

    #  def focus_workspace(self, direction):
    #
    #      workspace_name = self.workspace_name
    #      existing_workspaces = self.existing_workspaces
    #      num_of_containers_in_focused_workspace = self.num_of_containers_in_focused_workspace
    #
    #      if direction == "next":
    #          if workspace_name == existing_workspaces[-1] \
    #                  and num_of_containers_in_focused_workspace > 0:
    #                      to_workspace = existing_workspaces[-1] + 1
    #          elif workspace_name == existing_workspaces[-1] \
    #                  and num_of_containers_in_focused_workspace == 0:
    #                      to_workspace = existing_workspaces[0]
    #          else:
    #              current_workspace_index = existing_workspaces.index(workspace_name)
    #              to_workspace = existing_workspaces[current_workspace_index+1]
    #
    #      elif direction == "prev":
    #          existing_workspaces.reverse()
    #          if workspace_name == existing_workspaces[-1] \
    #                  and num_of_containers_in_focused_workspace > 0:
    #                      to_workspace = existing_workspaces[0] + 1
    #          else:
    #              current_workspace_index = existing_workspaces.index(workspace_name)
    #              to_workspace = existing_workspaces[current_workspace_index+1]
    #
    #      elif direction == "empty":
    #              to_workspace = self.empty_workspace


        #  self.swaywm.command(f"workspace number {to_workspace}")

        #  show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} workspace, <b>{to_workspace}</b>")


    def focus_window(self, direction):

        focused_window_id = self.focused_window.id

        windows = self.descendants

        window_id_title_list = [(window.id, window.name) for window in windows
                          if window.type in ("con", "floating_con")]

        if direction == "prev":
            window_id_title_list.reverse()

        all_windows_attrs = window_id_title_list * 2

        index2 = 0
        for idx, window_attrs in enumerate(all_windows_attrs):
            if window_attrs[0] == focused_window_id:
                index2 = idx + 1
                break

        focus_to_id = all_windows_attrs[index2][0]
        focus_to_title = all_windows_attrs[index2][1]

        self.swaywm.command(f"[con_id={focus_to_id}] focus")
        show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} window, <b>{focus_to_title}</b>")

    def focus_empty_workspace(self):

        #  empty_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
        empty_workspace = self.empty_workspace

        self.swaywm.command(f"workspace number {empty_workspace}")

        show_tooltip("<span foreground='#1793d1'></span>    focusing", f"next empty workspace, <b>{empty_workspace}</b>")

    def move_window_to_workspace(self, direction, focus):

        if direction == "next":
            pass  # nothing to be done
        elif direction == "prev":
            self.existing_workspaces.reverse()

        if self.workspace_name == self.existing_workspaces[-1]:
            if self.num_of_containers_in_focused_workspace > 1:
                empty_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
                to_workspace = empty_workspace
            else:
                to_workspace = self.existing_workspaces[0]
        else:
            current_workspace_index = self.existing_workspaces.index(self.workspace_name)
            to_workspace = self.existing_workspaces[current_workspace_index+1]

        if direction == "empty":  # please DEBUG ME;
            to_workspace = self.empty_workspace

        if focus:
            self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
        else:
            self.swaywm.command(f"move container to workspace number {to_workspace}")
        #  sway.command(f"workspace number {empty_workspace}")
        show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to {direction} workspace, <b>{to_workspace}</b>")

    def move_window_to_empty_workspace_focus(self):

        #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
        to_workspace = self.empty_workspace

        self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
        show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")

    def move_window_to_empty_workspace_no_focus(self):

        #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
        to_workspace = self.empty_workspace

        self.swaywm.command(f"move container to workspace number {to_workspace}")
        show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")

    def move_window_to_empty_workspace(self, focus):

        #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
        to_workspace = self.empty_workspace

        if focus:
            self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
        else:
            self.swaywm.command(f"move container to workspace number {to_workspace}")

        show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")

    def generate_attribute_dict(self):

        self.attribute_dict = { key: getattr(self, key) for key in BASE_DEFAULTS }

        return self.attribute_dict

