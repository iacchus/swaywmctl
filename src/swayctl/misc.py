import glob

from .defaults import (
        SUPPORTED_WIDTHS,
        DEFAULT_SHAPE,
        BASE_DEFAULTS,
        MODE_DEFAULT,
    )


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


def resolve_options(shape=DEFAULT_SHAPE, **overrides):
    if shape not in MODE_DEFAULT:
        raise ValueError(f"Unknown `shape`: {shape!r}")


    unknown = set(overrides) - set(BASE_DEFAULTS)
    if unknown:
        raise TypeError(f"Unknown option(s): {', '.join(sorted(unknown))}")

    resolved = {**BASE_DEFAULTS, **MODE_DEFAULT[shape]}
    for key, value in overrides.items():
        if value is not None:
            resolved[key] = value

    width = resolved['width']
    if width not in SUPPORTED_WIDTHS:
        raise ValueError(f"Unknown `width`: {width!r}")

    return resolved
