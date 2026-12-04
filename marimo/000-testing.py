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
    """)


@app.cell
def _(os):
    swaysock = os.environ['SWAYSOCK']
    SCRATCHPAD_NAME = "__i3_scratch"
    SCRATCHPAD_NAME2 = "scratchpad"
    return SCRATCHPAD_NAME, SCRATCHPAD_NAME2, swaysock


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
def _(root):
    outputs = [node.name for node in root.nodes]


@app.cell
def _(root):
    some_output = 1  # 0 is "__i3"
    workspaces_in_some_output = [(node.type, node.name) for node in root.nodes[some_output]]
    workspaces_in_some_output


@app.cell
def _():
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
