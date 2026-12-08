import click

direction_option = click.option(
    "-d",
    "--direction",
    type=click.Choice(["prev", "previous", "next"], case_sensitive=False),
    required=True,
    help="direction (prev, next)",
)

workspace_direction_option = click.option(
    "-d",
    "--direction",
    type=click.Choice(["prev", "previous", "next", "empty"], case_sensitive=False),
    default=None,
    help="direction (prev, next, empty)",
)

workspace_number_option = click.option(
    "-n",
    "--number",
    "target_workspace",
    type=str,
    default=None,
    help="Target workspace number or name",
)

focus_option = click.option(
    "--focus/--no-focus",
    "focus",
    default=False,
    show_default=True,
    help="Whether change focus together with the window moving",
)

main_epilog = """
<https://github.com/iacchus/swaywmctl>
"""

epilog = """\
Controls Sway Window Manager

<https://github.com/iacchus/swaywmctl>
"""
