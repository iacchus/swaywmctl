import os

import click

from ._version import __version__

from .options import (
        width_option,
        main_epilog,
        epilog,
        )


from . import SwayWMCtl

DEBUG = True if os.environ.get("DEBUG") else False


def _run_template(shape, **kwargs):
    sc = SwayWMCtl()
    dtg = DrawingTemplatesGenerator(shape=shape, **kwargs)

    dtg.do_draw()

    filename = kwargs.get("filename", "")
    if not filename:
        filename = dtg.generate_filename()

    result = dtg.write_file(filename=filename)

    if dtg.json_output:
        output = dtg.generate_json()
    else:
        output = dtg.generate_text()

    if result and not dtg.json_output:
        print(f"Created file `{dtg.filename}`.")

    print(output)


@click.group (help="Controls SwayWM" , epilog=main_epilog)
@click.version_option(version=__version__)
def swaywmctl():
    pass


@swaywmctl.command("square", epilog=epilog)
@width_option
def square_cmd(**kwargs):
    _run_template(shape="square", **kwargs)


@swaywmctl.command("circle", epilog=epilog)
@width_option

json_output_option
def circle_cmd(**kwargs):
    _run_template(shape="circle", **kwargs)


@swaywmctl.command("dots", epilog=epilog)
@width_option
def dots_cmd(**kwargs):
    _run_template(shape="dots", **kwargs)


if __name__ == "__main__":
    swaywmctl()
