"""Matched Class 37 coastal plans and the central sea-wall section."""

from illustrations import TEAL, document, dot, label, panel, rail
from maryport_class37_scene import COAST_X, LONG_TRAIN_MM
from maryport_coastal_shelf import NEW_FASCIA_X
from maryport_wall_routes_drawing import plan

WALL_X = 2750
SEA = "#bedbe1"
STONE = "#52676a"
CLIFF = "#afa28c"


def section_card(option: dict) -> str:
    scene = option["scene"]
    tray = next(item["points"] for item in option["shapes"] if item["kind"] == "deck")
    left, right, ground = 819, 1129, 368

    def x(point: float) -> int:
        return round(left + (point - NEW_FASCIA_X) * (right - left) / (WALL_X - NEW_FASCIA_X))

    wall = x(scene["mid_wall_x_mm"])
    cliff = x(scene["cliff_x_mm"])
    scenic = x(COAST_X)
    hidden = x((min(p[0] for p in tray) + max(p[0] for p in tray)) / 2)
    return "".join(
        (
            panel(794, 116, 359, 578),
            label(816, 151, "Seafront section", "heading"),
            label(816, 174, "Viewing well at left · east wall at right", "small"),
            rail(f"M {left} 218 H {right} M {left} 213 v 10 M {right} 213 v 10", STONE, 1),
            label((left + right) // 2, 207, "500 mm shelf", "note", "middle"),
            f'<path d="M {left} {ground + 24} H {wall + 5} L {wall + 8} {ground + 48} '
            f'H {left} Z" fill="{SEA}"/>',
            f'<path d="M {wall} {ground} H {right} V {ground + 14} H {wall + 10} '
            f'L {wall - 4} {ground + 45} L {wall - 14} {ground + 45} Z" fill="#d7e0d1"/>',
            rail(f"M {wall} {ground} L {wall - 14} {ground + 45}", STONE, 2),
            f'<path d="M {cliff - 10} {ground} L {cliff - 2} {ground - 48} '
            f"L {cliff + 10} {ground - 77} L {cliff + 20} {ground - 38} "
            f'V {ground} Z" fill="{CLIFF}" stroke="#80705c"/>',
            rail(f"M {cliff + 12} {ground - 58} H {right}", "#80705c", 1.3, dash="4 3"),
            rail(f"M {right} 228 V {ground + 60}", STONE, 1.1),
            dot(scenic, ground - 3, "#1d627e"),
            dot(hidden, ground - 3, TEAL),
            label(scenic, ground - 15, "Visible line", "small", "middle"),
            label(cliff, ground - 87, "Fixed cliff", "small", "middle"),
            label(hidden - 1, ground - 66, "Removable cap", "small", "middle"),
            label(hidden - 1, ground + 32, "Lift behind cliff", "small", "middle"),
            label(left, ground + 74, f"About {scene['mid_shore_mm']} mm to sea wall", "note"),
            label(left, ground + 100, "Leave the cap removable for access.", "small"),
            label(left, ground + 121, "Fit the tunnel mouths after checking", "small"),
            label(left, ground + 141, "the turnout envelopes and sightlines.", "small"),
        )
    )


def capacity_caption(option: dict, explanation: str) -> str:
    data = option["trainFit"]
    gap = data["usable_mm"] - LONG_TRAIN_MM - data["stop_mm"]
    usable = f"{data['usable_mm']:,.0f} mm usable"
    if gap < 0:
        return f"{usable}, {-gap:.0f} mm short on the long consist trial. {explanation}"
    return f"{usable}, {gap:.0f} mm spare on the long consist trial. {explanation}"


def class37_coast_svg(study: dict) -> str:
    options = {option["id"]: option for option in study["options"]}
    double = options["east-class37-double"]
    single = options["east-class37-single"]
    return document(
        1188,
        760,
        "Maryport R13 · Class 37 and three Mk3s",
        "Two east-wall proposals · matched north-up plans · 1,220 mm coupled trial",
        plan(
            study,
            double,
            36,
            "Double-access trial",
            capacity_caption(double, "See the checker for the north crossing constraint."),
        )
        + plan(
            study,
            single,
            415,
            "Singled east approaches",
            capacity_caption(single, "A single scenic road runs in front of the hidden lift."),
        )
        + section_card(single)
        + label(
            45,
            728,
            "Grey · accepted R13   Green · lift   Blue · seafront road and water   Purple dash · trial connections",
            "small",
        ),
        description="Compare east-wall lift and coastal options for a Class 37 and three Mk3 coaches, with a scenic section through the fixed cliff.",
    )
