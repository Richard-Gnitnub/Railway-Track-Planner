"""Full plan and two detail views for the north wall-side lift option."""

from collections.abc import Sequence

from illustrations import document, label, panel, rail
from maryport_wall_routes_drawing import BASE, WELL, filled, option_overlay, path, plan


def detail(study: dict, option: dict, name: str, bounds: list[int], left: int, caption: str) -> str:
    west, south, east, north = bounds
    scale = min(315 / (east - west), 366 / (north - south))
    width, height = (east - west) * scale, (north - south) * scale
    plot_left = left + (359 - width) / 2
    plot_top = 204 + (366 - height) / 2
    identifier = f"north-wall-detail-{left}"
    features = study["features"]

    def project(point: Sequence[float]) -> tuple[float, float]:
        return plot_left + scale * (point[0] - west), plot_top + scale * (north - point[1])

    return "".join(
        (
            panel(left, 116, 359, 578),
            label(left + 22, 151, name, "heading"),
            label(left + 22, 176, "Enlarged north-up plan", "small"),
            f'<defs><clipPath id="{identifier}"><rect x="{plot_left:.2f}" y="{plot_top:.2f}" '
            f'width="{width:.2f}" height="{height:.2f}"/></clipPath></defs>',
            f'<g clip-path="url(#{identifier})">',
            filled(features["ROOM"], project, WELL, "#a1aa9d"),
            filled(features["FIXED-BOARD"], project, "#e3e9dc"),
            filled(features["NE-LIFT-OUT"], project, "#d7e2d0"),
            filled(features["NE-DOOR-SWING"], project, "#edd7c7", "#bf9477"),
            rail(path(features["FASCIA"], project), "#88938a", 0.85),
            *(rail(path(points, project), BASE, 0.95) for points in study["tracks"].values()),
            option_overlay(option, project),
            "</g>",
            rail(f"M {left + 22} 601 h {100 * scale:.2f}", BASE, 1.2),
            label(round(left + 29 + 100 * scale), 605, "100 mm", "small"),
            label(left + 22, 635, caption, "small"),
        )
    )


def class37_north_wall_svg(study: dict) -> str:
    option = next(
        option for option in study["options"] if option["id"] == "east-class37-north-wall"
    )
    fit = option["trainFit"]
    spare = fit["usable_mm"] - fit["train_mm"] - fit["stop_mm"]
    capacity = f"{fit['usable_mm']:,.0f} mm usable on the trial tray. {abs(spare):g} mm "
    capacity += "spare after stops." if spare >= 0 else "short after stops."
    status = (
        "See the checker for the governing clearance."
        if option["status"] == "fails"
        else "Check stock and detailed pointwork."
    )
    return document(
        1188,
        760,
        "Maryport R13 · north wall-side approach",
        "One turnout replaces XO2. The wall-side Up to Carlisle is straight through the north throat.",
        plan(study, option, 36, "Wall-side proposal", capacity + " " + status)
        + detail(
            study,
            option,
            "North board turnout",
            [330, 2700, 1730, 3340],
            415,
            "Straight road · Up to Carlisle",
        )
        + detail(
            study,
            option,
            "North lift approach",
            [2180, 2000, 2750, 3010],
            794,
            "East-shelf junction · coast or lift",
        )
        + label(
            45,
            728,
            "Grey · accepted R13   Brown · pointwork   Green · single route and lift   Purple dash · new leads   Blue · coast",
            "small",
        ),
        description="Whole-room comparison and close-ups of the turnout replacing XO2 and the north lift approach.",
    )
