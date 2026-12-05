
import subprocess

import os
#  import sys

import i3ipc

from .misc import show_tooltip

SCRATCHPAD_NAME = "__i3_scratch"
SCRATCHPAD_NAME2 = "scratchpad"
I3SIGNATURE = "__i3"


def show_tooltip(title: str, details: str = "", seconds: float = 2.0) -> None:

    markup = f"{title} {details}"

    subprocess.run(["eww", "update", f"tooltip_markup={markup}"], check=True)
    subprocess.run(["eww", "open", "tooltip", "--duration",
                    f"{float(seconds)}s"], check=True)


def show_tooltip2(title: str, details: str = "", seconds: float = 2.0) -> None:

    markup = f"{title} {details}"

    subprocess.run(["eww", "update", f"tooltip2_markup={markup}"], check=True)
    subprocess.run(["eww", "open", "tooltip2", "--duration",
                    f"{float(seconds)}s"], check=True)


#  def get_next_empty_workspace(workspaces: list[int]):
#      first = 1
#      chosen = 0
#      for number in range(first, 11):
#          if number not in workspaces:
#              chosen = number
#              break
#      return chosen


#  def get_next_empty_workspace(workspaces):
#      workspaces_list = [int(workspace.name) for workspace in workspaces]
#      empty_workspace = max(workspaces_list) + 1
#      return empty_workspace
#  def get_next_workspace():
#      pass

#  def get_prev_workspace():
#      pass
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


def get_outputs(root):
    outputs = [node for node in root.nodes
               if not node.name.startswith(I3SIGNATURE)]
    return outputs


def get_workspaces_in_output(output):
  # Workspaces ficam em níveis abaixo de output.nodes (ex.: container "content")
  return [
      node
      for node in output.descendants()
      if node.type == "workspace" and node.name != "__i3_scratch"
  ]


def get_workspaces(output):
    workspaces = [node for node in output.nodes]
    return workspaces


def get_windows(workspace):
    #  windows = [node for node in workspace.nodes]
    windows = [node for node in workspace.descendants()]
    return windows


def get_workspace_children_number(workspace):
    #  return len(workspace.nodes)
    return len(workspace.descendants())


def workspace_has_children(workspace):
    return len(workspace.descendants()) > 0
    #  return len(workspace.nodes) > 0


def workspace_is_last(workspace, workspaces):
    #  return workspace == workspaces[-1]
    return workspace.name == workspaces[-1].name


def workspace_is_first(workspace, workspaces):
    return workspace.name == workspaces[0].name


def get_workspace_output(workspace):
    workspace_parent = workspace.parent
    while workspace_parent.type != "output":
        workspace_parent = workspace_parent.parent
    return workspace_parent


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


def get_focused_window(root):
  focused = root.find_focused()
  if focused and focused.type in ("con", "floating_con"):
    return focused
  return None  # Em workspace vazio não há janela focada


#  def focus_workspace(direction, workspaces, workspace):
#      #workspace = self.workspace
#      #workspaces = self.workspaces
#      workspaces_names = [int(workspace.name) for workspace in workspaces]
#
#      if direction == "next":
#
#          if workspace_is_last(workspace, workspaces) \
#                  and workspace_has_children(workspace):
#              to_workspace = int(workspaces[-1].name) + 1
#          elif workspace_is_last(workspace, workspaces) \
#                  and not workspace_has_children(workspace):
#              to_workspace = workspaces[0].name
#          else:
#              to_index = workspaces_names.index(int(workspace.name)) + 1
#              to_workspace = workspaces_names[to_index]
#      elif direction in ("prev", "previous"):
#          if workspace_is_first(workspace, workspaces):
#              to_workspace = int(workspaces[-1].name) + 1
#          else:
#              to_index = workspaces_names.index(int(workspace.name)) - 1
#              to_workspace = workspaces_names[to_index]
#      elif direction == "empty":
#          to_workspace = get_empty_workspace(workspaces)
#
#      return to_workspace


def focus_workspace(direction, workspaces, workspace):
    #workspace = self.workspace
    #workspaces = self.workspaces
    workspaces_names = [int(workspace.name) for workspace in workspaces]

    if direction == "next":

        to_workspace = get_next_workspace(workspaces=workspaces,
                                          workspace=workspace)
        #  if workspace_is_last(workspace, workspaces) \
        #          and workspace_has_children(workspace):
        #      to_workspace = int(workspaces[-1].name) + 1
        #  elif workspace_is_last(workspace, workspaces) \
        #          and not workspace_has_children(workspace):
        #      to_workspace = workspaces[0].name
        #  else:
        #      to_index = workspaces_names.index(int(workspace.name)) + 1
        #      to_workspace = workspaces_names[to_index]
    elif direction in ("prev", "previous"):
        to_workspace = get_prev_workspace(workspaces=workspaces,
                                          workspace=workspace)
        #  if workspace_is_first(workspace, workspaces):
        #      to_workspace = int(workspaces[-1].name) + 1
        #  else:
        #      to_index = workspaces_names.index(int(workspace.name)) - 1
        #      to_workspace = workspaces_names[to_index]
    elif direction == "empty":
        to_workspace = get_empty_workspace(workspaces)

    return to_workspace

#  def focus_on_window(direction, focused_window, descendants):
#
#      focused_window_id = focused_window.id
#
#      windows = descendants
#
#      window_id_title_list = [(window.id, window.name) for window in windows
#                        if window.type in ("con", "floating_con")]
#
#      if direction == "prev":
#          window_id_title_list.reverse()
#
#      all_windows_attrs = window_id_title_list * 2
#
#      index2 = 0
#      for idx, window_attrs in enumerate(all_windows_attrs):
#          if window_attrs[0] == focused_window_id:
#              index2 = idx + 1
#              break
#
#      focus_to_id = all_windows_attrs[index2][0]
#      focus_to_title = all_windows_attrs[index2][1]
#
#      #  self.swaywm.command(f"[con_id={focus_to_id}] focus")
#      #  show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} window, <b>{focus_to_title}</b>")
#


#  def focus_window(direction, focused_window, descendants):
#
#      focused_window_id = focused_window.id
#
#      windows = descendants
#
#      window_id_title_list = [(window.id, window.name) for window in windows
#                        if window.type in ("con", "floating_con")]
#
#      if direction == "prev":
#          window_id_title_list.reverse()
#
#      all_windows_attrs = window_id_title_list * 2
#
#      index2 = 0
#      for idx, window_attrs in enumerate(all_windows_attrs):
#          if window_attrs[0] == focused_window_id:
#              index2 = idx + 1
#              break
#
#      focus_to_id = all_windows_attrs[index2][0]
#      focus_to_title = all_windows_attrs[index2][1]
#
#      return (focus_to_id, focus_to_title)


def focus_window(direction, focused_window, descendants):

    focused_window_id = focused_window.id

    windows = descendants

    window_id_title_list = [(window.id, window.name) for window in windows
                      if window.type in ("con", "floating_con")]

    if direction == "next":
        focus_to_window_props = focus_next_window(focused_window, descendants)
    if direction == "prev":
        #  window_id_title_list.reverse()
        focus_to_window_props = focus_prev_window(focused_window, descendants)

    #  all_windows_attrs = window_id_title_list * 2

    #  index2 = 0
    #  for idx, window_attrs in enumerate(all_windows_attrs):
    #      if window_attrs[0] == focused_window_id:
    #          index2 = idx + 1
    #          break

    #  focus_to_id = all_windows_attrs[index2][0]
    #  focus_to_title = all_windows_attrs[index2][1]

    #  return (focus_to_id, focus_to_title)
    return focus_to_window_props


def focus_empty_workspace(workspaces):

    #  empty_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
    #  empty_workspace = self.empty_workspace
    empty_workspace = get_empty_workspace(workspaces)

    return empty_workspace

    #  self.swaywm.command(f"workspace number {empty_workspace}")
    #
    #  show_tooltip("<span foreground='#1793d1'></span>    focusing", f"next empty workspace, <b>{empty_workspace}</b>")


#  def move_window_to_workspace(direction, workspaces):
#
#      if direction == "next":
#          pass  # nothing to be done
#      elif direction == "prev":
#          self.existing_workspaces.reverse()
#
#      if self.workspace_name == self.existing_workspaces[-1]:
#          if self.num_of_containers_in_focused_workspace > 1:
#              empty_workspace = get_empty_workspace(workspaces=self.existing_workspaces)
#              to_workspace = empty_workspace
#          else:
#              to_workspace = self.existing_workspaces[0]
#      else:
#          current_workspace_index = self.existing_workspaces.index(self.workspace_name)
#          to_workspace = self.existing_workspaces[current_workspace_index+1]
#
#      if direction == "empty":  # please DEBUG ME;
#          to_workspace = self.empty_workspace
#
#      return to_workspace
#
#      #  if focus:
#      #      self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
#      #  else:
#      #      self.swaywm.command(f"move container to workspace number {to_workspace}")
#      #  #  sway.command(f"workspace number {empty_workspace}")
#      #  show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to {direction} workspace, <b>{to_workspace}</b>")
#      #


def move_window_to_workspace(direction, workspaces, workspace):

    if direction == "next":
        to_workspace = get_next_workspace(workspaces=workspaces,
                                          workspace=workspace)
        pass  # nothing to be done
    elif direction == "prev":
        #  self.existing_workspaces.reverse()
        to_workspace = get_prev_workspace(workspaces=workspaces,
                                          workspace=workspace)
    elif direction == "empty":
        to_workspace = get_empty_workspace(workspaces=workspaces)

    #  if self.workspace_name == self.existing_workspaces[-1]:
    #      if self.num_of_containers_in_focused_workspace > 1:
    #          empty_workspace = get_empty_workspace(workspaces=self.existing_workspaces)
    #          to_workspace = empty_workspace
    #      else:
    #          to_workspace = self.existing_workspaces[0]
    #  else:
    #      current_workspace_index = self.existing_workspaces.index(self.workspace_name)
    #      to_workspace = self.existing_workspaces[current_workspace_index+1]
    #
    #  if direction == "empty":  # please DEBUG ME;
    #      to_workspace = self.empty_workspace

    return to_workspace

    #  if focus:
    #      self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
    #  else:
    #      self.swaywm.command(f"move container to workspace number {to_workspace}")
    #  #  sway.command(f"workspace number {empty_workspace}")
    #  show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to {direction} workspace, <b>{to_workspace}</b>")
    #


#  def move_window_to_empty_workspace_focus(self):
#
#      #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
#      to_workspace = self.empty_workspace
#
#      self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
#      show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")
#
def move_window_to_empty_workspace_focus(workspaces):

    to_workspace = get_empty_workspace(workspaces=workspaces)
    #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
    #  to_workspace = self.empty_workspace

    #  self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
    #  show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")

    return to_workspace


#  def move_window_to_empty_workspace_no_focus(self):
#
#      #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
#      to_workspace = self.empty_workspace
#
#      self.swaywm.command(f"move container to workspace number {to_workspace}")
#      show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")
#

def move_window_to_empty_workspace_no_focus(workspaces):

    #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
    #  to_workspace = self.empty_workspace
    to_workspace = get_empty_workspace(workspaces=workspaces)

    #  self.swaywm.command(f"move container to workspace number {to_workspace}")
    #  show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")
    return to_workspace


def move_window_to_empty_workspace(workspaces):

    #  to_workspace = get_next_empty_workspace(workspaces=self.existing_workspaces)
    #  to_workspace = self.empty_workspace
    to_workspace = get_empty_workspace(workspaces=workspaces)

    #  if focus:
    #      self.swaywm.command(f"move container to workspace number {to_workspace}, workspace number {to_workspace}")
    #  else:
    #      self.swaywm.command(f"move container to workspace number {to_workspace}")
    #
    #  show_tooltip("<span foreground='#1793d1'></span>    moving window", f"to next empty workspace, <b>{to_workspace}</b>")

    return to_workspace
