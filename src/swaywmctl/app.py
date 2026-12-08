import os

import i3ipc

from .functions import (
    _sorted_workspaces,
    focus_empty_workspace,
    focus_window,
    focus_workspace,
    get_all_workspaces,
    get_focused_output,
    get_focused_workspace,
    get_output,
    get_output_workspace_range,
    get_outputs,
    get_workspaces_in_output,
    move_window_to_workspace,
)

I3SIGNATURE = "__i3"


def _workspace_cmd(target: int | str) -> str:
    if str(target).isdigit():
        return f"workspace number {target}"
    return f'workspace "{target}"'


def _move_to_workspace_cmd(target: int | str) -> str:
    if str(target).isdigit():
        return f"move container to workspace number {target}"
    return f'move container to workspace "{target}"'


class SwayWMCtl:
    """Controller for SwayWM navigation and container movement via i3ipc."""

    root: i3ipc.Con
    outputs: list[i3ipc.Con]
    workspaces: list[i3ipc.Con]

    output: i3ipc.Con | None
    workspace: i3ipc.Con | None
    window: i3ipc.Con | None

    focused_window: i3ipc.Con | None
    focused_workspace: i3ipc.Con | None
    descendants: list[i3ipc.Con]

    all_workspaces: dict[str, list[i3ipc.Con]]
    all_workspaces_list: list[i3ipc.Con]

    def __init__(self) -> None:
        swaysock = os.environ.get("SWAYSOCK")
        self.swaywm = (
            i3ipc.Connection(socket_path=swaysock)
            if swaysock
            else i3ipc.Connection()
        )
        self.update_attributes()

    def update_attributes(self) -> None:
        """Refresh the Sway IPC tree snapshot and derived state."""
        self.root = self.swaywm.get_tree()
        self.outputs = get_outputs(self.root)
        self.output = get_focused_output(self.root)
        self.workspace = get_focused_workspace(self.root)

        unsorted_workspaces = get_workspaces_in_output(self.output)
        self.workspaces = _sorted_workspaces(unsorted_workspaces)
        self.descendants = self.root.descendants()

        self.all_workspaces = get_all_workspaces(root=self.root)
        self.all_workspaces_list = [
            ws for wss in self.all_workspaces.values() for ws in wss
        ]

        self.focused_window = self.root.find_focused()
        self.window = self.focused_window
        self.focused_workspace = (
            self.focused_window.workspace()
            if self.focused_window is not None
            else None
        )

    def load_attributes(self) -> None:
        """Alias for update_attributes."""
        self.update_attributes()

    def focus_workspace(
        self,
        direction: str | None = None,
        target: int | str | None = None,
    ) -> None:
        if target is not None:
            self.swaywm.command(_workspace_cmd(target))
            return
        if direction is None:
            raise ValueError("Either direction or target must be provided")
        base, limit = get_output_workspace_range(self.outputs, self.output)
        to_workspace = focus_workspace(
            direction=direction,
            workspaces=self.workspaces,
            workspace=self.workspace,
            all_workspaces=self.all_workspaces_list,
            base=base,
            limit=limit,
        )
        self.swaywm.command(_workspace_cmd(to_workspace))

    def focus_window(self, direction: str) -> None:
        ws_descendants = (
            self.workspace.descendants()
            if self.workspace is not None
            else self.descendants
        )
        result = focus_window(direction, self.focused_window, ws_descendants)
        if result is None:
            return
        focus_to_id, _ = result
        self.swaywm.command(f"[con_id={focus_to_id}] focus")

    def focus_empty_workspace(self) -> None:
        base, limit = get_output_workspace_range(self.outputs, self.output)
        empty_workspace = focus_empty_workspace(
            workspaces=self.workspaces,
            all_workspaces=self.all_workspaces_list,
            workspace=self.workspace,
            base=base,
            limit=limit,
        )
        self.swaywm.command(_workspace_cmd(empty_workspace))

    def move_window_to_workspace(
        self,
        direction: str | None = None,
        focus: bool = False,
        target: int | str | None = None,
    ) -> None:
        if (
            self.focused_window is None
            or self.focused_window.type not in ("con", "floating_con")
        ):
            return

        if target is not None:
            to_workspace: int | str = target
        else:
            if direction is None:
                raise ValueError("Either direction or target must be provided")
            base, limit = get_output_workspace_range(self.outputs, self.output)
            to_workspace = move_window_to_workspace(
                direction=direction,
                workspaces=self.workspaces,
                workspace=self.workspace,
                all_workspaces=self.all_workspaces_list,
                base=base,
                limit=limit,
            )

        move_cmd = _move_to_workspace_cmd(to_workspace)
        if focus:
            command = f"{move_cmd}, {_workspace_cmd(to_workspace)}"
        else:
            command = move_cmd

        self.swaywm.command(command)

    def move_window_to_output(self, direction: str, focus: bool = False) -> None:
        if (
            self.focused_window is None
            or self.focused_window.type not in ("con", "floating_con")
        ):
            return

        to_output = get_output(
            direction=direction,
            outputs=self.outputs,
            output=self.output,
        )

        if focus:
            command = (
                f'move container to output "{to_output}", '
                f"[con_id={self.focused_window.id}] focus"
            )
        else:
            command = f'move container to output "{to_output}"'

        self.swaywm.command(command)

    def focus_output(self, direction: str) -> None:
        to_output = get_output(
            direction=direction,
            outputs=self.outputs,
            output=self.output,
        )
        self.swaywm.command(f'focus output "{to_output}"')
