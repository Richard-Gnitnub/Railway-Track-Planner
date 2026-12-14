"""Full plan and enlarged end fits for the Maryport coastal single line."""

from collections.abc import Sequence

from illustrations import COPPER, document, dot, label, panel, rail
from maryport_wall_routes_drawing import BASE, WELL, filled, option_overlay, path, plan

PLOT_TOP = 209
PLOT_HEIGHT = 378


def detail(study: dict, option: dict, view: dict, left: int, scale: float) -> str:
    west, south, east, north = view["bounds"]
    width, height = (east - west) * scale, (north - south) * scale
    plot_left = left + (359 - width) / 2
    plot_top = PLOT_TOP + (PLOT_HEIGHT - height) / 2
    identifier = f"coastal-detail-{view['id']}"
    features = study["features"]

    def project(point: Sequence[float]) -> tuple[float, float]:
        return plot_left + scale * (point[0] - west), plot_top + scale * (north - point[1])

    evidence = option["endEvidence"][view["id"]]
    toe_x, toe_y = map(round, project(evidence["toe"]))
    bar_x = left + 22
    bar_y = 594
    bar_end = bar_x + scale * 100
    return "".join(
        (
            panel(left, 116, 359, 578),
            label(left + 22, 151, view["label"], "heading"),
            label(left + 22, 176, "Enlarged plan · north up", "small"),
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
            dot(toe_x, toe_y, COPPER, 3.25),
            "</g>",
            label(toe_x - 8, toe_y + 5, "Up toe", "small", "end"),
            rail(
                f"M {bar_x} {bar_y} H {bar_end:.2f} M {bar_x} {bar_y - 4} v 8 "
                f"M {bar_end:.2f} {bar_y - 4} v 8",
                BASE,
                1.1,
            ),
            label(round(bar_end + 7), bar_y + 4, "100 mm", "small"),
            label(left + 22, 619, f"{evidence['clear_tray_mm']} mm to lift tray", "label"),
            label(left + 22, 643, f"{evidence['clear_shelf_mm']} mm inside shelf outline", "note"),
            label(left + 22, 664, "Minimum clearance beyond trial stock", "small"),
        )
    )


def coastal_junctions_svg(study: dict) -> str:
    option = next(option for option in study["options"] if option["id"] == "east-coastal-junctions")
    detail_views = {view["id"]: view for view in option["detailViews"]}
    scale = PLOT_HEIGHT / max(
        view["bounds"][3] - view["bounds"][1] for view in detail_views.values()
    )
    return document(
        1188,
        760,
        "Maryport R13 · coastal single-line junctions",
        "Both junctions connect to the accepted Up main · measured centreline and stock-envelope fit",
        plan(
            study,
            option,
            36,
            "East coastal proposal",
            "The Up main can take the coastal route at either end. The central lift retains both hidden roads.",
        )
        + detail(study, option, detail_views["north"], 415, scale)
        + detail(study, option, detail_views["south"], 794, scale)
        + label(
            45,
            728,
            "Rust · turnout route   Purple dash · connecting lead   Blue · coastal main   Green · lift   Grey · accepted R13",
            "small",
        ),
        description=(
            "Full Maryport plan and matched close-ups of the north and south Up-main junctions "
            "with their measured tray and shelf clearance margins."
        ),
    )
