import os
import sys

import i3ipc

from .functions import show_tooltip

from .misc import (
        resolve_options
        )

from .defaults import (
    BASE_DEFAULTS,
)

SWAYSOCK = os.environ['SWAYSOCK']
SCRATCHPAD_NAME = "__i3_scratch"
SCRATCHPAD_NAME2 = "scratchpad"

class SwayWMCtl:

    direction: str  # prev / next


    def __init__(self,
                 swaysock=SWAYSOCK,
                 direction=None,
             ):


        resolved = resolve_options(
                 direction=direction,
             )

        for key, value in resolved.items():
            setattr(self, key, value)

        if not swaysock:
            swaysock = os.environ['SWAYSOCK']

        self.swaywm = i3ipc.Connection(socket_path=SWAYSOCK)

        self.root = self.swaywm.get_tree()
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

    def focus_workspace(self, direction):

        workspace_name = self.workspace_name
        existing_workspaces = self.existing_workspaces
        num_of_containers_in_focused_workspace = self.num_of_containers_in_focused_workspace

        if direction == "next":
            if workspace_name == existing_workspaces[-1] \
                    and num_of_containers_in_focused_workspace > 0:
                        to_workspace = existing_workspaces[-1] + 1
            elif workspace_name == existing_workspaces[-1] \
                    and num_of_containers_in_focused_workspace == 0:
                        to_workspace = existing_workspaces[0]
            else:
                current_workspace_index = existing_workspaces.index(workspace_name)
                to_workspace = existing_workspaces[current_workspace_index+1]

        elif direction == "prev":
            existing_workspaces.reverse()
            if workspace_name == existing_workspaces[-1] \
                    and num_of_containers_in_focused_workspace > 0:
                        to_workspace = existing_workspaces[0] + 1
            else:
                current_workspace_index = existing_workspaces.index(workspace_name)
                to_workspace = existing_workspaces[current_workspace_index+1]


        self.swaywm.command(f"workspace number {to_workspace}")

        show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} workspace, <b>{to_workspace}</b>")

        exit(0)

    def focus_window(self, direction):

        focused_window_id = self.focused_window.id

        windows = self.descendants
        #  window_id_list = [window.id for window in windows
        #                    if window.type in ("con", "floating_con")]

        window_id_title_list = [(window.id, window.name) for window in windows
                          if window.type in ("con", "floating_con")]
        #  window_id_title_list = [(window.id, window.app_id) for window in windows
        #                    if window.type in ("con", "floating_con")]

        if direction == "prev":
            #  window_id_list.reverse()
            window_id_title_list.reverse()

        #  window_gen = itertools.cycle(window_id_list)
        #  window_gen = itertools.cycle(window_id_title_list)

        #  num_of_windows = len(window_id_list)
        #  all_windows = window_id_list * 2

        all_windows_attrs = window_id_title_list * 2

        #  index = 0

        #  for idx, window_id in enumerate(all_windows):
        #      if window_id == focused_id:
        #          index = idx + 1
        #          break

        index2 = 0
        for idx, window_attrs in enumerate(all_windows_attrs):
            if window_attrs[0] == focused_window_id:
                index2 = idx + 1
                break

        #  focus_to_id = all_windows[index]

        focus_to_id = all_windows_attrs[index2][0]
        focus_to_title = all_windows_attrs[index2][1]

        self.swaywm.command(f"[con_id={focus_to_id}] focus")
        show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} window, <b>{focus_to_title}</b>")


    def generate_attribute_dict(self):
        self.attribute_dict = { key: getattr(self, key) for key in BASE_DEFAULTS }

        return self.attribute_dict

