import click

#  from .defaults import SUPPORTED_FORMATS
#  from .defaults import BASE_DEFAULTS

direction_option = click.option("-d", "--direction",
                                   type=str,
                                   default="next",
                                   show_default=True,
                                   help="direction (prev, next, empty)"
                                )

focus_option = click.option("--focus/--no-focus",
                                  "focus",
                                  default=True,
                                  show_default=True,
                                  help="Whether change focus together with"
                                       " the window moving"
                                )
#                                    "equidistant with the line below.")
#  width_option = click.option("--width",
#                              type=int,
#                              default=None,
#                              metavar="<width>",
#                              show_default=True,
#                              help="Width for the generated png image")


#  height_option = click.option("--height",
#                               type=int,
#                               default=None,
#                               metavar="<height>",
#                               show_default=True,
#                               help="Height for the generated png image")
#
#
#  spacing_option = click.option("--spacing",
#                                type=int,
#                                default=None,
#                                metavar="<spacing>",
#                                show_default=True,
#                                help="Margin/padding between the shapes, "
#                                     "in pixels")
#
#
#  columns_option = click.option("--columns",
#                                type=int,
#                                default=None,
#                                metavar="<num_of_cols>",
#                                show_default=True,
#                                help="How many shapes to draw in a line")
#
#
#  page_option = click.option("--page",
#                             type=str,
#                             default=None,
#                             metavar="<page_type>",
#                             show_default=True,
#                             help="Page format for pdf "
#                                  "(see below)")  # "a4" etc... type is Choice
#
#
#  dpi_option = click.option("--dpi",
#                            type=int,
#                            default=None,
#                            metavar="<dpi_resolution>",
#                            show_default=True,
#                            help="Resolution for the PDF document")
#                                 # 72, 288 etc
#
#
#  dont_interlace_option = click.option("--dont-interlace/--interlace",
#                                       "dont_interlace",
#                               default=None,
#                               show_default=True,
#                               #  help="[`circle` only] Don't interlace when using "
#                               help="Don't interlace when using "
#                                    "circles as shape; align all lines instead")
#
#
#  equidistant_option = click.option("--equidistant/--no-equidistant",
#                                    "equidistant",
#                               default=None,
#                               show_default=True,
#                               help="Make circles' origins "
#                                    "equidistant with the line below.")
#
#
#  number_of_dots_option = click.option("--number-of-dots",
#                                type=int,
#                                default=None,
#                                metavar="<number_of_dots>",
#                                show_default=True,
#                                help="[`dots` only] How many random dots to draw")
#
#
#  file_format_option = click.option("-f", "--format",
#                                    "file_format",
#                                    type=click.Choice(SUPPORTED_FORMATS,
#                                                      case_sensitive=False),
#                                    default=None,
#                                    #  show_default=BASE_DEFAULTS['file_format'],
#                                    show_default=True,
#                                    help=f"Output format. Values are "
#                                         f"{SUPPORTED_FORMATS} "
#                                         f"[default: "
#                                         f"{BASE_DEFAULTS['file_format']}]")
#
#
#
#  fill_color_option = click.option("--fill-color",
#                                   type=str,
#                                   default=None,
#                                   metavar="<color>",
#                                   show_default=True,
#                                   help="Color to fill the shapes (see below)"
#                                   )
#
#
#  stroke_color_option = click.option("--stroke-color",
#                                     type=str,
#                                     default=None,
#                                     metavar="<color>",
#                                     show_default=True,
#                                     help="Color of the shapes' outline "
#                                          "(see below)")
#
#
#  background_color_option = click.option("--background-color",
#                                         type=str,
#                                         default=None,
#                                         metavar="<color>",
#                                         show_default=True,
#                                         help="Background color of the page "
#                                         "(see below)")
#
#
#  stroke_width_option = click.option("--stroke-width",
#                                     type=float,
#                                     default=None,
#                                     metavar="<width>",
#                                     show_default=True,
#                                     help="Width of the shapes' outline")
#
#
#  filename_option = click.option("--filename",
#                                type=str,
#                                default=None,
#                                metavar="<filename>",
#                                show_default=False,
#                                help="Choose a filename different from the "
#                                     "default one.")
#
#
#  footer_option = click.option("--footer",
#                               is_flag=True,
#                               flag_value=True,
#                               show_default=True,
#                               default=None,
#                               help="Show footer")
#
#
#  dont_center_option = click.option("--dont-center/--center", "dont_center",
#                                    default=None,
#                                    show_default=True,
#                                    help="Don't center the content vertically "
#                                         "(align the content to top, leaving the "
#                                         "whitespace below)")
#
#
#  json_output_option = click.option("--json-output/--no-json-output", "json_output",
#                                    default=None,
#                                    show_default=True,
#                                    help="Output parameters as JSON")


main_epilog = f"""
<https://github.com/iacchus/swaywmctl>
"""


epilog = f"""\
Controls Sway Window Manager

<https://github.com/iacchus/swaywmctl>
"""

