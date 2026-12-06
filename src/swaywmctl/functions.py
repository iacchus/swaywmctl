#
#  import subprocess
#
#  import os
#  #  import sys
#
#  import i3ipc

#  from typing import TYPE_CHECKING
#
#  if TYPE_CHECKING:
#      from i3ipc import Con


#  SCRATCHPAD_NAME = "__i3_scratch"
#  SCRATCHPAD_NAME2 = "scratchpad"
I3SIGNATURE = "__i3"


def _sorted_workspaces(workspaces):
  return sorted(
      workspaces,
      key=lambda w: int(w.name) if w.name and str(w.name).isdigit() else 0,
  )


def get_next_workspace(workspaces, workspace):
  ordered = _sorted_workspaces(workspaces)
  ws_nums = [int(ws.name) for ws in ordered]
  curr_num = int(workspace.name)

  if workspace_is_last(workspace, ordered) and workspace_has_children(workspace):
    return ws_nums[-1] + 1
  if workspace_is_last(workspace, ordered) and not workspace_has_children(
      workspace
  ):
    return int(ordered[0].name)

  to_index = ws_nums.index(curr_num) + 1
  return ws_nums[to_index]


def get_prev_workspace(workspaces, workspace):
  ordered = _sorted_workspaces(workspaces)
  ws_nums = [int(ws.name) for ws in ordered]
  curr_num = int(workspace.name)

  if workspace_is_first(workspace, ordered):
    return ws_nums[-1] + 1

  to_index = ws_nums.index(curr_num) - 1
  return ws_nums[to_index]


def get_empty_workspace(workspaces):
    workspaces_list = [int(workspace.name) for workspace in workspaces]
    empty_workspace = max(workspaces_list) + 1

    return empty_workspace


def _cycle_window(
    focused_window, descendants, step: int
) -> tuple[int, str] | None:
  if focused_window is None:
    return None

  windows = [
      (w.id, w.name or "")
      for w in descendants
      if w.type in ("con", "floating_con")
  ]
  if not windows:
    return None

  ids = [w_id for w_id, _ in windows]
  if focused_window.id not in ids:
    return windows[0]

  curr_idx = ids.index(focused_window.id)
  next_idx = (curr_idx + step) % len(windows)
  return windows[next_idx]


def focus_next_window(focused_window, descendants) -> tuple[int, str] | None:

  return _cycle_window(focused_window, descendants, step=1)


def focus_prev_window(focused_window, descendants) -> tuple[int, str] | None:

    return _cycle_window(focused_window, descendants, step=-1)


def get_outputs(root: "Con"):
    outputs = [node for node in root.nodes
               if not node.name.startswith(I3SIGNATURE)]
    return outputs


def get_workspaces_in_output(output: "Con"):
    return [
        node
        for node in output.descendants()
        if node.type == "workspace" and node.name != "__i3_scratch"
    ]


def get_all_workspaces(root: "Con") -> dict[list["str", "Con"]]:
    outputs = get_outputs(root)

    all_workspaces = dict()

    for output in outputs:
        unsorted_output_workspaces =  [
            node
            for node in output.descendants()
            if node.type == "workspace" and node.name != "__i3_scratch"
        ]
        output_workspaces = _sorted_workspaces(unsorted_output_workspaces)
        all_workspaces.update({output.name: output_workspaces})

    return all_workspaces


#  def get_all_workspaces_flat(root: "Con") -> list[tuple["Con", "Con"]]:
#      outputs = get_outputs(root)
#
#      all_workspaces = list()
#
#      for output in outputs:
#          output_workspaces =  [
#              (output, node)
#              for node in output.descendants()
#              if node.type == "workspace" and node.name != "__i3_scratch"
#              ]
#          all_workspaces.extend(output_workspaces)
#
#      return all_workspaces


#  def get_all_workspaces_names(root: "Con") -> list[str]:
#
#   workspace_names = [f"{output.name}: {ws.name}"
#                      for output, ws in get_all_workspaces_flat(root)]
#
#   return workspace_names


#  def get_windows(workspace):
#      windows = [node for node in workspace.descendants()]
#      return windows


#  def get_workspace_children_count(workspace):
#      return len(workspace.descendants())


def workspace_has_children(workspace):
    return len(workspace.descendants()) > 0


def workspace_is_last(workspace, workspaces):
    return workspace.name == workspaces[-1].name


def workspace_is_first(workspace, workspaces):
    return workspace.name == workspaces[0].name


#  def get_workspace_output(workspace):
#      workspace_parent = workspace.parent
#      while workspace_parent.type != "output":
#          workspace_parent = workspace_parent.parent
#      return workspace_parent


def get_focused_output(root):
    focused = root.find_focused()

    if focused.type != "output":
        focused_parent = focused.parent
        while focused_parent.type != "output":
            focused_parent = focused_parent.parent
        return focused_parent
    else:
        return focused


def get_focused_workspace(root):

    focused = root.find_focused()

    return focused.workspace()


#  def get_focused_window(root):
#    focused = root.find_focused()
#    if focused and focused.type in ("con", "floating_con"):
#      return focused
#    return None  # Em workspace vazio não há janela focada


def focus_workspace(direction, workspaces, workspace):

    if direction == "next":

        to_workspace = get_next_workspace(workspaces=workspaces,
                                          workspace=workspace)

    elif direction in ("prev", "previous"):
        to_workspace = get_prev_workspace(workspaces=workspaces,
                                          workspace=workspace)
    elif direction == "empty":
        to_workspace = get_empty_workspace(workspaces)

    return to_workspace


def focus_window(direction, focused_window, descendants):

    if direction == "next":
        focus_to_window_props = focus_next_window(focused_window, descendants)

    elif direction == "prev":
        focus_to_window_props = focus_prev_window(focused_window, descendants)

    return focus_to_window_props


def focus_empty_workspace(workspaces):

    empty_workspace = get_empty_workspace(workspaces)

    return empty_workspace


def get_output(direction, outputs, output):

    outputs_names = [o.name for o in outputs * 2]

    if outputs_names[0] == output.name:
        del(outputs_names[0])

    index = outputs_names.index(output.name)

    if direction == "next":
        output = outputs_names[index+1]

    elif direction == "prev":
        output = outputs_names[index-1]

    return output


def get_next_output(outputs, output):

    outputs_names = [o.name for o in outputs * 2]

    if outputs_names[0] == output.name:
        del(outputs_names[0])

    index = outputs_names.index(output.name)

    output = outputs_names[index+1]

    return output


def get_prev_output(outputs, output):

    outputs_names = [o.name for o in outputs * 2]

    if outputs_names[0] == output.name:
        del(outputs_names[0])

    index = outputs_names.index(output.name)

    output = outputs_names[index-1]

    return output


def move_window_to_workspace(direction, workspaces, workspace):

    if direction == "next":
        to_workspace = get_next_workspace(workspaces=workspaces,
                                          workspace=workspace)
    elif direction == "prev":
        to_workspace = get_prev_workspace(workspaces=workspaces,
                                          workspace=workspace)
    elif direction == "empty":
        to_workspace = get_empty_workspace(workspaces=workspaces)

    return to_workspace


def focus_output(direction, outputs, output):
    # FIXME

    outputs_names = [o.name for o in outputs * 2]
    if outputs_names[0] == output.name:
        del(outputs_names[0])
    index = outputs_names.index(output.name)

    if direction == "next":
        to_output = outputs_names[index+1]
    elif direction == "prev":
        to_output = outputs_names[index-1]

    return to_output


