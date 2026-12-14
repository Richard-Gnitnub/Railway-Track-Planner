"""Matched-scale Maryport wall transfer diagrams."""

from collections.abc import Callable, Sequence
from textwrap import wrap

from illustrations import COPPER, TEAL, document, label, panel, rail

BASE = "#718276"
LIFT = "#197368"
STAGE = "#366387"
APPROACH = "#634f83"
GUIDE = "#8e7451"
WELL = "#fcfaef"

type Project = Callable[[Sequence[float]], tuple[float, float]]


def path(points: Sequence[Sequence[float]], project: Project) -> str:
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in map(project, points))


def filled(
    points: Sequence[Sequence[float]],
    project: Project,
    fill: str,
    edge: str = "none",
    opacity: float = 1,
) -> str:
    return (
        f'<path d="{path(points, project)} Z" fill="{fill}" fill-opacity="{opacity}" '
        f'fill-rule="evenodd" stroke="{edge}" stroke-width="1"/>'
    )


def option_overlay(option: dict, project: Project) -> str:
    colours = {
        "envelope": ("none", GUIDE),
        "deck": ("#83bca8", LIFT),
        "guide": ("#dbca9f", GUIDE),
        "staging": ("#a1bfd7", STAGE),
        "approach": ("none", APPROACH),
        "shelf-extension": ("#e7c58d", "#a87833"),
        "shore": ("#bedbe1", "#75a8b3"),
        "sea-wall": ("none", "#52676a"),
        "single-approach": ("none", "#24634b"),
        "withdrawn": ("none", "#84817a"),
        "coastal-rail": ("none", "#1d627e"),
        "cliff": ("#b9ad98", "#72624d"),
        "turnout": ("none", "#8e462e"),
        "rail": ("none", TEAL),
        "intrusion": ("#e0a079", COPPER),
    }
    layers = []
    priorities = {"shelf-extension": 0, "shore": 1, "approach": 3, "turnout": 4}
    for shape in sorted(option["shapes"], key=lambda shape: priorities.get(shape["kind"], 2)):
        fill, edge = colours[shape["kind"]]
        points = shape["points"]
        if shape["closed"]:
            layers.append(filled(points, project, fill, edge, 0.50))
        else:
            dash = "4 3" if shape["kind"] in ("approach", "withdrawn") else ""
            layers.append(rail(path(points, project), edge, 1.8, dash=dash))
    return "".join(layers)


def plan(study: dict, option: dict, left: int, title: str, caption: str | None = None) -> str:
    features = study["features"]
    y_north = max(y for _, y in features["ROOM"])

    def project(point: Sequence[float]) -> tuple[float, float]:
        return left + 24 + 0.113 * point[0], 209 + 0.113 * (y_north - point[1])

    parts = [panel(left, 116, 359, 578), label(left + 22, 151, title, "heading")]
    parts.extend(
        (
            filled(features["ROOM"], project, WELL, "#a1aa9d"),
            filled(features["FIXED-BOARD"], project, "#e3e9dc"),
            filled(features["NE-LIFT-OUT"], project, "#d7e2d0"),
            filled(features["NE-DOOR-SWING"], project, "#edd7c7", "#bf9477"),
            rail(path(features["FASCIA"], project), "#88938a", 0.85),
            *(rail(path(points, project), BASE, 0.75) for points in study["tracks"].values()),
            option_overlay(option, project),
        )
    )
    for index, line in enumerate(
        wrap(caption or option["summary"], width=47, max_lines=4, placeholder="…")
    ):
        parts.append(label(left + 22, 611 + index * 17, line, "small"))
    return "".join(parts)


def comparison_svg(study: dict) -> str:
    options = study["options"]
    west = next(option for option in options if option["family"] == "elevator")
    smallest = next(option for option in options if option["id"] == "helix-r600-west")
    longer = next(option for option in options if option["id"] == "helix-oval95-long-ns-west")
    return document(
        1188,
        760,
        "Maryport R13 · wall-side transfers",
        "Matched north-up plans · fixed shelves in grey-green · viewing well in cream",
        plan(study, west, 36, "West-wall train lift")
        + plan(study, smallest, 415, "R600 circle · west")
        + plan(study, longer, 794, "Longer oval · north–south")
        + label(
            45,
            728,
            "Green · moving tray or helix track   Blue · fixed roads   Ochre · frame or deck edge   Orange · projection and door sweep",
            "small",
        ),
        description="Compare a west-wall elevator, R600 circle and longer oval against the accepted R13 shelves.",
    )


def east_lift_svg(study: dict) -> str:
    options = {option["id"]: option for option in study["options"]}
    return document(
        1188,
        760,
        "Maryport R13 · feed the east lift",
        "Matched north-up plans · lift, feeds and standing roads stay over or below the existing shelves",
        plan(
            study,
            options["east-headshunt-connection"],
            36,
            "Extend the headshunt",
            "Run level from the headshunt onto the tray. At the lower stop, reverse onto the fixed south berth.",
        )
        + plan(
            study,
            options["east-inline-up"],
            415,
            "Lift on the Up main",
            "Follow the accepted Up rail at the top dock. Continue south under the existing curve at the lower dock.",
        )
        + plan(
            study,
            options["east-offset-ramp"],
            794,
            "Direct ramp · fails grade",
            "This approach drops 8.8 mm at 2% with eased ends. The offset upper dock needs a 130 mm drop.",
        )
        + label(
            45,
            728,
            "Grey · accepted R13   Green · moving tray   Dashed purple · approach   Blue · staging   Ochre · guide frame",
            "small",
        ),
        description="Compare a level extension beyond the R13 headshunt, a lift on the accepted Up tangent, and the rejected ramp to the offset lift.",
    )
