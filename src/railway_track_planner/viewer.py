"""Build an offline inspection view from the planner's own SVG exports."""

from collections.abc import Sequence
from html import escape
from importlib.resources import files
from math import isfinite
from xml.etree import ElementTree

_SVG_TAG = "{http://www.w3.org/2000/svg}svg"


def document(panels: Sequence[tuple[str, str]]) -> str:
    """Embed one export or an aligned before-and-after pair in a local HTML file."""
    if len(panels) not in (1, 2):
        raise ValueError("The viewer requires one SVG or a before-and-after pair")

    frame = None
    sections = []
    for title, drawing in panels:
        svg = drawing.strip()
        if svg.startswith("<?xml "):
            svg = svg.partition("?>")[2].lstrip()
        try:
            root = ElementTree.fromstring(svg)
            view_box = tuple(float(value) for value in root.get("viewBox", "").split())
        except (ElementTree.ParseError, ValueError) as error:
            raise ValueError("Viewer requires a planner SVG with a numeric viewBox") from error
        if (
            root.tag != _SVG_TAG
            or len(view_box) != 4
            or not all(isfinite(value) for value in view_box)
            or min(view_box[2:]) <= 0
        ):
            raise ValueError("Viewer requires a planner SVG with a valid viewBox")
        if frame is not None and frame != view_box:
            raise ValueError("Comparison SVGs must have the same drawing frame")
        frame = view_box
        number = len(sections) + 1
        sections.append(
            f'<section class="panel" aria-labelledby="panel-{number}">'
            f'<h2 id="panel-{number}">{escape(title)}</h2>'
            '<div class="drawing" tabindex="0" '
            f'aria-label="{escape(title)} drawing. Use arrow keys to pan and plus or minus to zoom.">'
            f"{svg}</div></section>"
        )

    template = files(__package__).joinpath("viewer.html").read_text(encoding="utf-8")
    return template.replace("<!-- DRAWINGS -->", "\n".join(sections), 1)
