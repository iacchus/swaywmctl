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
    tasks = []
    for screen in screens:
        tasks.append(
            open_eww_window("tooltip_top", f"top_{screen}", screen, duration)
        )
        tasks.append(
            open_eww_window("tooltip_bottom", f"bottom_{screen}", screen, duration)
        )
    await asyncio.gather(*tasks)
