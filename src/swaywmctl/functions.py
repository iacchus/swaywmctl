from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from i3ipc import Con

I3SIGNATURE = "__i3"
SCRATCHPAD_NAME = "__i3_scratch"
OUTPUT_WORKSPACE_STRIDE = 100


def _normalize_direction(direction: str | None) -> str:
    if not isinstance(direction, str):
        raise TypeError(f"Direction must be a string, got {direction!r}")
    normalized = direction.strip().lower()
    if normalized == "previous":
        return "prev"
    return normalized


def _is_numeric_workspace(workspace: Con) -> bool:
    return bool(workspace.name and str(workspace.name).isdigit())


def _numeric_workspace_numbers(workspaces: list[Con]) -> list[int]:
    return sorted({int(w.name) for w in workspaces if _is_numeric_workspace(w)})


def _sorted_workspaces(workspaces: list[Con]) -> list[Con]:
    return sorted(
        workspaces,
        key=lambda w: (0, int(w.name)) if _is_numeric_workspace(w) else (1, w.name or ""),
    )


def get_output_workspace_range(
    outputs: list[Con],
    output: Con | None,
    stride: int = OUTPUT_WORKSPACE_STRIDE,
) -> tuple[int, int]:
    """Return the inclusive (base, limit) workspace number range for an output."""
    if not outputs or output is None:
        return (1, stride - 1)
    names = [o.name for o in outputs]
    idx = names.index(output.name) if output.name in names else 0
    base = idx * stride + 1
    limit = (idx + 1) * stride - 1
    return (base, limit)


def _first_free_in_range(
    all_used_nums: set[int],
    base: int,
    limit: int,
) -> int:
    for candidate in range(base, limit + 1):
        if candidate not in all_used_nums:
            return candidate
    return max(all_used_nums, default=base - 1) + 1


def _next_free_after(
    start: int,
    all_used_nums: set[int],
    base: int,
    limit: int,
) -> int:
    begin = max(start + 1, base)
    for candidate in range(begin, limit + 1):
        if candidate not in all_used_nums:
            return candidate
    return _first_free_in_range(all_used_nums, base, limit)


def _first_empty_on_screen(
    curr_num: int,
    all_used_nums: set[int],
    base: int,
    limit: int,
) -> int:
    """Return the lowest free workspace in [base, limit], staying on curr_num if already first."""
    if curr_num < base or curr_num > limit:
        return _first_free_in_range(all_used_nums, base, limit)
    for candidate in range(base, curr_num):
        if candidate not in all_used_nums:
            return candidate
    return curr_num


def get_next_workspace(
    workspaces: list[Con],
    workspace: Con | None,
    all_workspaces: list[Con] | None = None,
    base: int = 1,
    limit: int = OUTPUT_WORKSPACE_STRIDE - 1,
) -> int | str:
    global_source = all_workspaces if all_workspaces is not None else workspaces
    all_used_nums = set(_numeric_workspace_numbers(global_source))

    if workspace is None:
        return _first_free_in_range(all_used_nums, base, limit)

    ordered = _sorted_workspaces(workspaces)
    if not ordered:
        return _first_free_in_range(all_used_nums, base, limit)

    if not _is_numeric_workspace(workspace):
        names = [w.name for w in ordered]
        if workspace.name not in names:
            return ordered[0].name
        idx = names.index(workspace.name)
        if idx == len(ordered) - 1:
            if workspace_has_children(workspace):
                return _first_free_in_range(all_used_nums, base, limit)
            return int(ordered[0].name) if _is_numeric_workspace(ordered[0]) else ordered[0].name
        nxt = ordered[idx + 1]
        return int(nxt.name) if _is_numeric_workspace(nxt) else nxt.name

    numeric_ws = [w for w in ordered if _is_numeric_workspace(w)]
    ws_nums = [int(ws.name) for ws in numeric_ws]
    curr_num = int(workspace.name)

    if curr_num not in ws_nums:
        return ws_nums[0] if ws_nums else _first_free_in_range(all_used_nums, base, limit)

    if len(ws_nums) == 1 and not workspace_has_children(workspace):
        return _first_empty_on_screen(curr_num, all_used_nums, base, limit)

    if curr_num == ws_nums[-1]:
        if workspace_has_children(workspace):
            return _next_free_after(curr_num, all_used_nums, base, limit)
        return ws_nums[0]

    to_index = ws_nums.index(curr_num) + 1
    return ws_nums[to_index]


def get_prev_workspace(
    workspaces: list[Con],
    workspace: Con | None,
    all_workspaces: list[Con] | None = None,
    base: int = 1,
    limit: int = OUTPUT_WORKSPACE_STRIDE - 1,
) -> int | str:
    global_source = all_workspaces if all_workspaces is not None else workspaces
    all_used_nums = set(_numeric_workspace_numbers(global_source))

    if workspace is None:
        return _first_free_in_range(all_used_nums, base, limit)

    ordered = _sorted_workspaces(workspaces)
    if not ordered:
        return _first_free_in_range(all_used_nums, base, limit)

    if not _is_numeric_workspace(workspace):
        names = [w.name for w in ordered]
        if workspace.name not in names:
            return ordered[0].name
        idx = names.index(workspace.name)
        if idx == 0:
            return _first_free_in_range(all_used_nums, base, limit)
        prev_ws = ordered[idx - 1]
        return int(prev_ws.name) if _is_numeric_workspace(prev_ws) else prev_ws.name

    numeric_ws = [w for w in ordered if _is_numeric_workspace(w)]
    ws_nums = [int(ws.name) for ws in numeric_ws]
    curr_num = int(workspace.name)

    if curr_num not in ws_nums:
        return ws_nums[-1] if ws_nums else _first_free_in_range(all_used_nums, base, limit)

    if len(ws_nums) == 1 and not workspace_has_children(workspace):
        return _first_empty_on_screen(curr_num, all_used_nums, base, limit)

    if curr_num == ws_nums[0]:
        if workspace_has_children(workspace):
            return _first_free_in_range(all_used_nums, base, limit)
        return ws_nums[-1]

    to_index = ws_nums.index(curr_num) - 1
    return ws_nums[to_index]


def get_empty_workspace(
    workspaces: list[Con],
    all_workspaces: list[Con] | None = None,
    workspace: Con | None = None,
    base: int = 1,
    limit: int = OUTPUT_WORKSPACE_STRIDE - 1,
) -> int:
    global_source = all_workspaces if all_workspaces is not None else workspaces
    all_used_nums = set(_numeric_workspace_numbers(global_source))

    if workspace is not None and _is_numeric_workspace(workspace) and not workspace_has_children(workspace):
        return _first_empty_on_screen(int(workspace.name), all_used_nums, base, limit)

    return _first_free_in_range(all_used_nums, base, limit)


def _is_leaf_window(node: Con) -> bool:
    if node.type not in ("con", "floating_con"):
        return False
    if getattr(node, "nodes", None) or getattr(node, "floating_nodes", None):
        return False
    return (
        getattr(node, "pid", None) is not None
        or getattr(node, "app_id", None) is not None
        or getattr(node, "window", None) is not None
    )


def _cycle_window(
    focused_window: Con | None,
    descendants: list[Con],
    step: int,
) -> tuple[int, str] | None:
    if focused_window is None:
        return None

    windows = [
        (w.id, w.name or "")
        for w in descendants
        if _is_leaf_window(w)
    ]
    if not windows:
        return None

    ids = [w_id for w_id, _ in windows]
    if focused_window.id not in ids:
        return windows[0]

    curr_idx = ids.index(focused_window.id)
    next_idx = (curr_idx + step) % len(windows)
    return windows[next_idx]


def focus_next_window(focused_window: Con | None, descendants: list[Con]) -> tuple[int, str] | None:
    return _cycle_window(focused_window, descendants, step=1)


def focus_prev_window(focused_window: Con | None, descendants: list[Con]) -> tuple[int, str] | None:
    return _cycle_window(focused_window, descendants, step=-1)


def get_outputs(root: Con) -> list[Con]:
    outputs = [
        node for node in root.nodes
        if node.name and not node.name.startswith(I3SIGNATURE)
    ]
    return sorted(
        outputs,
        key=lambda o: (
            getattr(getattr(o, "rect", None), "x", 0),
            getattr(getattr(o, "rect", None), "y", 0),
            o.name,
        ),
    )


def get_workspaces_in_output(output: Con | None) -> list[Con]:
    if output is None:
        return []
    return [
        node
        for node in output.descendants()
        if node.type == "workspace" and node.name != SCRATCHPAD_NAME
    ]


def get_all_workspaces(root: Con) -> dict[str, list[Con]]:
    outputs = get_outputs(root)
    all_workspaces: dict[str, list[Con]] = {}

    for output in outputs:
        unsorted_output_workspaces = get_workspaces_in_output(output)
        output_workspaces = _sorted_workspaces(unsorted_output_workspaces)
        all_workspaces[output.name] = output_workspaces

    return all_workspaces


def workspace_has_children(workspace: Con) -> bool:
    return len(workspace.descendants()) > 0


def workspace_is_last(workspace: Con, workspaces: list[Con]) -> bool:
    if not workspaces:
        return False
    return workspace.name == workspaces[-1].name


def workspace_is_first(workspace: Con, workspaces: list[Con]) -> bool:
    if not workspaces:
        return False
    return workspace.name == workspaces[0].name


def get_focused_output(root: Con) -> Con | None:
    focused = root.find_focused()
    if focused is None:
        outputs = get_outputs(root)
        return outputs[0] if outputs else None

    current = focused
    while current is not None and current.type != "output":
        current = current.parent

    if current is None or (current.name and current.name.startswith(I3SIGNATURE)):
        outputs = get_outputs(root)
        return outputs[0] if outputs else None

    return current


def get_focused_workspace(root: Con) -> Con | None:
    focused = root.find_focused()
    if focused is None:
        return None
    return focused.workspace()


def focus_workspace(
    direction: str,
    workspaces: list[Con],
    workspace: Con | None,
    all_workspaces: list[Con] | None = None,
    base: int = 1,
    limit: int = OUTPUT_WORKSPACE_STRIDE - 1,
) -> int | str:
    norm = _normalize_direction(direction)

    if norm == "next":
        return get_next_workspace(
            workspaces=workspaces,
            workspace=workspace,
            all_workspaces=all_workspaces,
            base=base,
            limit=limit,
        )
    if norm == "prev":
        return get_prev_workspace(
            workspaces=workspaces,
            workspace=workspace,
            all_workspaces=all_workspaces,
            base=base,
            limit=limit,
        )
    if norm == "empty":
        return get_empty_workspace(
            workspaces=workspaces,
            all_workspaces=all_workspaces,
            workspace=workspace,
            base=base,
            limit=limit,
        )

    raise ValueError(f"Invalid workspace direction: {direction!r}")


def focus_window(
    direction: str,
    focused_window: Con | None,
    descendants: list[Con],
) -> tuple[int, str] | None:
    norm = _normalize_direction(direction)

    if norm == "next":
        return focus_next_window(focused_window, descendants)
    if norm == "prev":
        return focus_prev_window(focused_window, descendants)

    raise ValueError(f"Invalid window direction: {direction!r}")


def focus_empty_workspace(
    workspaces: list[Con],
    all_workspaces: list[Con] | None = None,
    workspace: Con | None = None,
    base: int = 1,
    limit: int = OUTPUT_WORKSPACE_STRIDE - 1,
) -> int:
    return get_empty_workspace(
        workspaces=workspaces,
        all_workspaces=all_workspaces,
        workspace=workspace,
        base=base,
        limit=limit,
    )


def get_output(direction: str, outputs: list[Con], output: Con | None) -> str:
    norm = _normalize_direction(direction)
    if norm not in ("next", "prev"):
        raise ValueError(f"Invalid output direction: {direction!r}")

    if not outputs:
        raise ValueError("No outputs available")

    if len(outputs) == 1 or output is None:
        return outputs[0].name

    outputs_names = [o.name for o in outputs]
    if output.name not in outputs_names:
        return outputs_names[0]

    index = outputs_names.index(output.name)
    step = 1 if norm == "next" else -1
    return outputs_names[(index + step) % len(outputs_names)]


def get_next_output(outputs: list[Con], output: Con | None) -> str:
    return get_output("next", outputs, output)


def get_prev_output(outputs: list[Con], output: Con | None) -> str:
    return get_output("prev", outputs, output)


def move_window_to_workspace(
    direction: str,
    workspaces: list[Con],
    workspace: Con | None,
    all_workspaces: list[Con] | None = None,
    base: int = 1,
    limit: int = OUTPUT_WORKSPACE_STRIDE - 1,
) -> int | str:
    return focus_workspace(
        direction=direction,
        workspaces=workspaces,
        workspace=workspace,
        all_workspaces=all_workspaces,
        base=base,
        limit=limit,
    )


def focus_output(direction: str, outputs: list[Con], output: Con | None) -> str:
    return get_output(direction, outputs, output)
