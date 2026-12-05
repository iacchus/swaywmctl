import glob
import subprocess

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from i3ipc import Con

from .defaults import (
        DEFAULT_MODE,
        #  SUPPORTED_DIRECTIONS,
        BASE_DEFAULTS,
        MODE_DEFAULT,
    )

def show_tooltip(output_list: list[tuple[str, "Con"]],
                 place: str,
                 title: str,
                 details: str = "",
                 seconds: float = 2.0,
                 ) -> None:

    if not place in ("top", "left", "bottom", "right"):
        raise Exception("Invalid place for tooltip," , place)

    markup = f"{title} {details}"


    #  if isinstance(output, str):
    #      output_list = [output]
    #  else:
    #      output_list = output

    commands = list()

    for output_data in output_list:
        output = output_data[1]
        output_name = output_data[0]
        commands.append("eww update"
                        f" tooltip_{place}_{output_name}_markup=\"{markup}\""
                        f" && eww open tooltip_{place}_{output_name}"
                        f" --screen {output} --duration {float(seconds)}s")

        #  subprocess.run([f"eww",
        #                  f"update",
        #                  f"tooltip_{place}_{output_name}_markup={markup}"
        #                  ], check=True)

        #  subprocess.run(["eww",
        #                  "open",
        #                  f"tooltip_{place}_{output_name}",
        #                  "--screen",
        #                  f"{output}",
        #                  "--duration",
        #                  f"{float(seconds)}s",],
        #                 check=True)

    command = " && ".join(commands)
    print(command)
    subprocess.run(command, shell=True, check=True)

#  def show_tooltip2(title: str, details: str = "", seconds: float = 2.0) -> None:
#
#      markup = f"{title} {details}"
#
#      subprocess.run(["eww", "update", f"tooltip2_markup={markup}"], check=True)
#      subprocess.run(["eww", "open", "tooltip2", "--duration",
#                      f"{float(seconds)}s"], check=True)

def get_filename_number(filename):
    filename_without_extension = filename.split(".")[0]
    number = filename_without_extension.split("-")[1]

    return number if number.isdecimal() else -1


def create_filename(prefix, extension):

    filename_wildcard = f"{prefix}-*.{extension}"
    files = glob.glob(filename_wildcard)
    numbers = [int(get_filename_number(filename)) for filename in files]
    next_number = 0
    if numbers:
        next_number = max(numbers) + 1
    next_number_str = str(next_number).zfill(3)
    filename = f"{prefix}-{next_number_str}.{extension}"

    return filename


def is_pair(var):
    return bool(var%2==0)


def resolve_options(mode=DEFAULT_MODE, **overrides):
    if mode not in MODE_DEFAULT:
        raise ValueError(f"Unknown `mode`: {mode!r}")

    unknown = set(overrides) - set(BASE_DEFAULTS)
    if unknown:
        raise TypeError(f"Unknown option(s): {', '.join(sorted(unknown))}")

    resolved = {**BASE_DEFAULTS, **MODE_DEFAULT[mode]}
    for key, value in overrides.items():
        if value is not None:
            resolved[key] = value


    return resolved
