import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os
    import i3ipc

    return i3ipc, os


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    from swaywmctl import SwayWMCtl


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    * https://i3ipc-python.readthedocs.io/en/latest/index.html
    * https://i3ipc-python.readthedocs.io/en/latest/con.html
    """)


@app.cell
def _(os):
    swaysock = os.environ['SWAYSOCK']
    SCRATCHPAD_NAME = "__i3_scratch"
    SCRATCHPAD_NAME2 = "scratchpad"
    I3SIGNATURE = "__i3"
    return I3SIGNATURE, SCRATCHPAD_NAME, SCRATCHPAD_NAME2, swaysock


@app.cell
def _(i3ipc, swaysock: str):
    swaywm = i3ipc.Connection(socket_path=swaysock)
    return (swaywm,)


@app.cell
def _(swaywm):
    root = swaywm.get_tree()
    return (root,)


@app.cell
def _(root):
    descendants = root.descendants()
    return (descendants,)


@app.cell
def _(SCRATCHPAD_NAME: str, SCRATCHPAD_NAME2: str, descendants: list):
    existing_workspaces = [int(workspace.name) for workspace in descendants
                           if workspace.type == "workspace"
                           and workspace.name != SCRATCHPAD_NAME
                           and workspace.name != SCRATCHPAD_NAME2]
    existing_workspaces.sort()
    existing_workspaces


@app.cell
def _(root):
    focused_window = root.find_focused()
    return (focused_window,)


@app.cell
def _(focused_window):
    focused_workspace = focused_window.workspace()
    focused_workspace
    return (focused_workspace,)


@app.cell
def _(focused_workspace):
    workspace_name = int(focused_workspace.name)
    workspace_name


@app.cell
def _(focused_workspace):
    num_of_containers_in_focused_workspace = len(focused_workspace.descendants())
    num_of_containers_in_focused_workspace


@app.cell
def _(descendants: list):
    [(descendant.type, descendant.name) for descendant in descendants]


@app.cell
def _(swaywm):
    swaywm.get_tree().name


@app.cell
def _(I3SIGNATURE: str, root):
    outputs = [node.name for node in root.nodes if not node.name.startswith(I3SIGNATURE)]
    outputs


@app.cell
def _(root):
    some_output = 1  # 0 is "__i3"
    workspaces_in_some_output = [(node.type, node.name) for node in root.nodes[some_output]]
    workspaces_in_some_output
    return (some_output,)


@app.cell
def _(root, some_output: int):
    # root / output / workspace / window

    some_workspace = 0
    windows_in_some_workspace = [(node.parent.parent.type, node.parent.parent.name, node.parent.type, node.parent.name, node.type, node.name) for node in root.nodes[some_output].nodes[some_workspace]]
    windows_in_some_workspace


@app.cell
def _(root, some_output: int):
    # root / output / workspace / window

    some_workspace2 = 0
    windows_in_some_workspace2 = [{ 
        "parent_parent_type": node.parent.parent.type,
        "parent_parent_name": node.parent.parent.name,
        "parent_type": node.parent.type,
        "parent_name": node.parent.name,
        "node_type": node.type,
        "node_name": node.name}
                                  for node in root.nodes[some_output].nodes[some_workspace2]]
    windows_in_some_workspace2


@app.cell
def _(root):
    root.find_focused().type


@app.cell
def _(root):
    from swaywmctl.functions import get_focused_output
    get_focused_output(root).name
    return (get_focused_output,)


@app.cell
def _(get_focused_output, root):
    [node.name for node in get_focused_output(root).nodes]


@app.cell
def _(root):
    from swaywmctl.functions import get_focused_workspace
    get_focused_workspace(root).name


@app.cell
def _(root):
    from swaywmctl.functions import get_focused_window
    get_focused_window(root).name


@app.cell
def _(swaywm):
    [output.name for output in swaywm.get_outputs()]


@app.cell
def _(swaywm):
    swaywm.get_workspaces()


@app.cell
def _(swaywm):
    [ws.name for ws in swaywm.get_workspaces()]


@app.cell
def _(swaywm):
    [input.name for input in swaywm.get_inputs()]


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
