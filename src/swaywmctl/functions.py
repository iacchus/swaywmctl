
import subprocess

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

 
def get_next_empty_workspace(workspaces: list[int]):
    first = 1
    chosen = 0
    for number in range(first, 11):
        if number not in workspaces:
            chosen = number
            break
    return chosen


def get_outputs(root):
    outputs = [node for node in root.nodes
               if not node.name.startswith(I3SIGNATURE)]
    return outputs


#  def get_workspaces_in_output(output):
#      #  all_workspaces = swaywm.get_workspaces()
#      #  workspaces = [workspace for workspace in all_workspaces
#      #                if workspace.output == output.name]
#      workspaces = [node for node in output.nodes if node.type == "workspace"]
#      return workspaces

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
    return workspace == workspaces[-1]

def workspace_is_first(workspace, workspaces):
    return workspace == workspaces[0]
#  def get_window_output(window):
#      return window.parent.parent


#  def get_workspace_output(workspace):
#      return workspace.parent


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

    #  if focused.type != "workspace":
    #      focused_parent = focused.parent
    #      while focused_parent.type != "output":
    #          focused_parent = focused_parent.parent
    #      return focused_parent
    #  else:
    #      return focused

    return focused.workspace()


#  def get_focused_window(root):
#      focused = root.find_focused()
#      if focused.type in ("con", "floating_con"):
#          return focused
#      else:
#          raise Exception("Error in get_focused_window.")
def get_focused_window(root):
  focused = root.find_focused()
  if focused and focused.type in ("con", "floating_con"):
    return focused
  return None  # Em workspace vazio não há janela focada


