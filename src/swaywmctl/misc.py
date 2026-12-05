#  import glob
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

def show_tooltip(output_list: list[str],
                 place: str,
                 title: str,
                 details: str = "",
                 seconds: float = 2.0,
                 ) -> None:

    if not place in ("top", "left", "bottom", "right"):
        raise Exception("Invalid place for tooltip," , place)

    markup = f"{title} {details}"


    commands = list()

    for output in output_list:

        commands.append("eww update"
                        f" tooltip_{place}_markup=\"{markup}\""
                        f" && eww open tooltip_{place} --id {place}-{output}"
                        f" --screen {output} --duration {float(seconds)}s")


    command = " && ".join(commands)
    print(command)
    subprocess.run(command, shell=True, check=True)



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
