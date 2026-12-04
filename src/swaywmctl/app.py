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

        sway = i3ipc.Connection(socket_path=SWAYSOCK)

        root = sway.get_tree()
        descendants = root.descendants()

        existing_workspaces = [int(workspace.name) for workspace in descendants
                               if workspace.type == "workspace"
                               and workspace.name != SCRATCHPAD_NAME
                               and workspace.name != SCRATCHPAD_NAME2]

        existing_workspaces.sort()

        focused_window = root.find_focused()
        focused_workspace = focused_window.workspace()
        workspace_name = int(focused_workspace.name)
        num_of_containers_in_focused_workspace = len(focused_workspace.descendants())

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


        sway.command(f"workspace number {to_workspace}")

        show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} workspace, <b>{to_workspace}</b>")

        exit(0)

    def generate_attribute_dict(self):
        self.attribute_dict = { key: getattr(self, key) for key in BASE_DEFAULTS }

        return self.attribute_dict

