import asyncio
import json


async def update_eww_vars(updates: dict[str, str]) -> None:
    if not updates:
        return
    args = ["eww", "update", *(f"{k}={v}" for k, v in updates.items())]
    proc = await asyncio.create_subprocess_exec(
        *args,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0 and stderr:
        print(f"[eww update] erro: {stderr.decode().strip()}")


async def get_active_eww_windows() -> dict[str, str]:
    """Return {window_id: window_name} currently open in eww."""
    proc = await asyncio.create_subprocess_exec(
        "eww",
        "active-windows",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    stdout, _ = await proc.communicate()
    if proc.returncode != 0 or not stdout:
        return {}
    windows: dict[str, str] = {}
    for line in stdout.decode(errors="ignore").splitlines():
        if ":" in line:
            wid, wname = line.split(":", 1)
            windows[wid.strip()] = wname.strip()
    return windows


def _is_temp_top_or_bottom_id(wid: str, wname: str) -> bool:
    if wname == "tooltip_top" and wid.startswith("top_"):
        return wid.removeprefix("top_").isdigit()
    if wname == "tooltip_bottom" and wid.startswith("bottom_"):
        return wid.removeprefix("bottom_").isdigit()
    return False


def _has_permanent_top_bottom_windows(active_windows: dict[str, str]) -> bool:
    """Return True when permanent ($mod+d) tooltip_top/tooltip_bottom windows are open."""
    for wid, wname in active_windows.items():
        if wname in ("tooltip_top", "tooltip_bottom") and not _is_temp_top_or_bottom_id(wid, wname):
            return True
    return False


async def close_eww_windows(win_ids: list[str]) -> None:
    if not win_ids:
        return
    proc = await asyncio.create_subprocess_exec(
        "eww",
        "close",
        *win_ids,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0 and stderr:
        print(f"[eww close] erro: {stderr.decode().strip()}")


async def open_eww_window(
    window: str, win_id: str, screen: str, duration: str = "2s"
) -> None:
    proc = await asyncio.create_subprocess_exec(
        "eww",
        "open",
        window,
        "--id",
        win_id,
        "--screen",
        screen,
        "--duration",
        duration,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await proc.communicate()
    if proc.returncode != 0 and stderr:
        print(f"[{win_id}] erro: {stderr.decode().strip()}")


def make_tooltip_items(icon: str, label: str, value: str) -> str:
    items = [
        {"text": icon, "class": "icon"},
        {"text": label, "class": "label"},
    ]
    if value:
        items.append({"text": value, "class": "value-pill"})
    return json.dumps(items)


def make_bottom_tooltip(swaywmctl) -> str:
    items = []
    all_workspaces = list(swaywmctl.all_workspaces.items())
    active_output_name = swaywmctl.output.name if swaywmctl.output else None
    focused_ws_name = (
        swaywmctl.focused_workspace.name
        if swaywmctl.focused_workspace
        else None
    )

    for i, (output_name, workspaces) in enumerate(all_workspaces):
        output_class = (
            "output_active" if output_name == active_output_name else "output"
        )
        items.append({"text": output_name, "class": output_class})

        for workspace in workspaces:
            ws_class = (
                "selected"
                if workspace.name == focused_ws_name
                else "workspace"
            )
            items.append({"text": workspace.name, "class": ws_class})

        if i < len(all_workspaces) - 1:
            items.append({"text": "|", "class": "separator"})

    return json.dumps(items)


async def show_tooltips(
    top_items: str,
    bottom_items: str,
    screen: str = "0",
    duration: str = "2s",
) -> None:
    await show_tooltips_on_screens(
        top_items=top_items,
        bottom_items=bottom_items,
        screens=[screen],
        duration=duration,
    )


async def show_tooltips_on_screens(
    top_items: str,
    bottom_items: str,
    screens: list[str],
    duration: str = "2s",
) -> None:
    if not screens:
        return

    await update_eww_vars(
        {
            "tooltip_top_items": top_items,
            "tooltip_bottom_items": bottom_items,
        }
    )

    active_windows = await get_active_eww_windows()
    temp_open = [
        wid
        for wid, wname in active_windows.items()
        if _is_temp_top_or_bottom_id(wid, wname)
    ]

    # If permanent ($mod+d) windows are open, only close any leftover temporary windows
    # and let the permanent windows display the updated vars.
    if _has_permanent_top_bottom_windows(active_windows):
        await close_eww_windows(temp_open)
        return

    # Close existing temporary windows before reopening so eww's --duration timer
    # starts cleanly and never gets stuck on already-open IDs.
    if temp_open:
        await close_eww_windows(temp_open)

    tasks = []
    for screen in screens:
        tasks.append(
            open_eww_window("tooltip_top", f"top_{screen}", screen, duration)
        )
        tasks.append(
            open_eww_window("tooltip_bottom", f"bottom_{screen}", screen, duration)
        )
    await asyncio.gather(*tasks)
