import asyncio
#  import glob
import json
import subprocess

#  from typing import TYPE_CHECKING
#
#  if TYPE_CHECKING:
#      from i3ipc import Con

#  from .defaults import (
#          DEFAULT_MODE,
#          #  SUPPORTED_DIRECTIONS,
#          BASE_DEFAULTS,
#          MODE_DEFAULT,
#      )

#  def show_tooltip(output_list: list[str],
#                   place: str,
#                   title: str,
#                   details: str = "",
#                   seconds: float = 2.0,
#                   ) -> None:
#
#      if not place in ("top", "left", "bottom", "right"):
#          raise Exception("Invalid place for tooltip," , place)
#
#      markup = f"{title} {details}"
#
#      commands = list()
#
#      for output in output_list:
#
#          commands.append("eww update"
#                          f" tooltip_{place}_markup=\"{markup}\""
#                          f" && eww open tooltip_{place} --id {place}-{output}"
#                          f" --screen {output} --duration {float(seconds)}s")
#
#
#      command = " && ".join(commands)
#      print(command)
#      #  subprocess.run(command, shell=True, check=True)
#      subprocess.run(command, shell=True)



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


async def open_eww_window(window: str, win_id: str, screen: str, duration: str = "2s") -> None:
    proc = await asyncio.create_subprocess_exec(
        "eww", "open", window, "--id", win_id, "--screen", screen, "--duration", duration,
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


def make_bottom_tooltip(swaywmctl):
    swaywmctl.update_attributes()

    items = []
    all_workspaces = list(swaywmctl.all_workspaces.items())

    for i, (output_name, workspaces) in enumerate(all_workspaces):
        output_class = (
            "output_active"
            if output_name == swaywmctl.output.name
            else "output"
        )
        items.append({"text": output_name, "class": output_class})

        for workspace in workspaces:
            ws_class = (
                "selected"
                if workspace.name == swaywmctl.focused_workspace.name
                else "workspace"
            )
            items.append({"text": workspace.name, "class": ws_class})

        if i < len(all_workspaces) - 1:
            items.append({"text": "|", "class": "separator"})

    return json.dumps(items)


async def show_tooltips(
    top_items: str,
    bottom_items: str,
    left_items: str = "[]",
    screen: str = "0",
    duration: str = "2s",
) -> None:
    await update_eww_vars({
        "tooltip_top_items": top_items,
        "tooltip_bottom_items": bottom_items,
        "tooltip_left_items": left_items,
    })
    tasks = [
        open_eww_window("tooltip_top", f"top_{screen}", screen, duration),
        open_eww_window("tooltip_bottom", f"bottom_{screen}", screen, duration),
    ]
    if left_items != "[]":
        tasks.append(open_eww_window("tooltip_left", f"left_{screen}", screen, duration))

    await asyncio.gather(*tasks)

#  async def show_tooltips(
#      #  top_markup: str,
#      top_items: str,
#      #  bottom_markup: str,
#      bottom_items: str,
#      screen: str = "0",
#      duration: str = "2s",
#  ) -> None:
#      #  await update_eww_vars({
#      #      "tooltip_top_markup": top_markup,
#      #      "tooltip_bottom_markup": bottom_markup,
#      #  })
#      await update_eww_vars({
#          "tooltip_top_items": top_items,
#          "tooltip_bottom_items": bottom_items,
#      })
#      await asyncio.gather(
#          open_eww_window("tooltip_top", f"top_{screen}", screen, duration),
#          open_eww_window("tooltip_bottom", f"bottom_{screen}", screen, duration),
#      )


#  def show_tooltip(output_list: list[str],
#                   place: str,
#                   text: str,
#                   seconds: float = 2.0,
#                   ) -> None:
#
#      if not place in ("top", "left", "bottom", "right"):
#          raise Exception("Invalid place for tooltip," , place)
#
#      markup = text
#
#      commands = list()
#
#      for output in output_list:
#
#          commands.append("eww update"
#                          f" tooltip_{place}_markup=\"{markup}\""
#                          f" && eww open tooltip_{place} --id {place}-{output}"
#                          f" --screen {output} --duration {float(seconds)}s")
#
#
#      command = " && ".join(commands)
#      print(command)
#      #  subprocess.run(command, shell=True, check=True)
#      subprocess.run(command, shell=True)



#  def get_filename_number(filename):
#      filename_without_extension = filename.split(".")[0]
#      number = filename_without_extension.split("-")[1]
#
#      return number if number.isdecimal() else -1


#  def create_filename(prefix, extension):
    #
    #  filename_wildcard = f"{prefix}-*.{extension}"
    #  files = glob.glob(filename_wildcard)
    #  numbers = [int(get_filename_number(filename)) for filename in files]
    #  next_number = 0
    #  if numbers:
    #      next_number = max(numbers) + 1
    #  next_number_str = str(next_number).zfill(3)
    #  filename = f"{prefix}-{next_number_str}.{extension}"
    #
    #  return filename
#

#  def is_pair(var):
#      return bool(var%2==0)


#  def resolve_options(mode=DEFAULT_MODE, **overrides):
#      if mode not in MODE_DEFAULT:
#          raise ValueError(f"Unknown `mode`: {mode!r}")
#
#      unknown = set(overrides) - set(BASE_DEFAULTS)
#      if unknown:
#          raise TypeError(f"Unknown option(s): {', '.join(sorted(unknown))}")
#
#      resolved = {**BASE_DEFAULTS, **MODE_DEFAULT[mode]}
#      for key, value in overrides.items():
#          if value is not None:
#              resolved[key] = value
#
#
#      return resolved
