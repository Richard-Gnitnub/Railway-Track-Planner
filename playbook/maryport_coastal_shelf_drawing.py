"""Plan and shelf section for the east-wall coastal proposal."""

from illustrations import TEAL, document, dot, label, panel, rail
from maryport_wall_routes_drawing import plan

BLUE = "#1d627e"
FASCIA = "#a87833"
OUTLINE = "#859185"
CLIFF = "#afa28c"


def shore_section(section: dict) -> str:
    wall = section["wall_x_mm"]
    accepted = section["accepted_fascia_x_mm"]
    proposed = section["proposed_fascia_x_mm"]
    coast = section["coastal_x_mm"]
    coast_label = "Single coastal road" if len(coast) == 1 else "Seafront pair"
    hidden = section["lift_x_mm"]
    width = wall - proposed
    increase = accepted - proposed

    def px(x: float) -> int:
        return round(460 + (x - proposed) * 1.24)

    left, old, right = px(proposed), px(accepted), px(wall)
    cliff_x = px(section["cliff_x_mm"])
    coast_centre = round(sum(map(px, coast)) / len(coast))
    lift_centre = round(sum(map(px, hidden)) / 2)
    lower = section["lower_railhead_mm"]
    top_y = 335
    lower_y = top_y + round(abs(lower) * 0.49)
    text = [
        panel(415, 116, 738, 578),
        label(439, 151, f"Across the shelf at y = {section['station_mm']:,.0f} mm", "heading"),
        label(
            439, 174, "Viewing well at left · east wall at right · rail heights schematic", "small"
        ),
        rail(f"M {left} 210 H {right} M {left} 204 v 12 M {right} 204 v 12", OUTLINE, 1),
        label((left + right) // 2, 201, f"{width:g} mm trial shelf", "label", "middle"),
        rail(f"M {left} 244 H {old} M {left} 238 v 12 M {old} 238 v 12", FASCIA, 1.5),
        label((left + old) // 2, 236, f"+{increase:g}", "small", "middle"),
        rail(f"M {old} 249 V 440", "#8a826c", 1, dash="4 4"),
        rail(f"M {left} {top_y} H {right} M {right} 218 V {lower_y + 20}", OUTLINE, 2),
        rail(f"M {left} {top_y} H {old}", FASCIA, 5),
        f'<path d="M {left + 2} {top_y - 13} H {px(coast[0]) - 26} '
        f'L {px(coast[0]) - 16} {top_y} H {left + 2} Z" fill="#c4dce1"/>',
        f'<path d="M {cliff_x - 21} {top_y} L {cliff_x - 8} {top_y - 66} '
        f"L {cliff_x + 14} {top_y - 90} L {cliff_x + 32} {top_y - 25} "
        f'V {top_y} Z" fill="{CLIFF}" stroke="#80705c"/>',
        rail(f"M {cliff_x + 18} {top_y - 76} H {right}", "#80705c", 1.5, dash="5 4"),
        label(lift_centre, top_y - 86, "Removable scenic cap", "small", "middle"),
        rail(f"M {px(hidden[0]) - 18} {lower_y} H {px(hidden[-1]) + 18}", "#bdcfc1", 3),
        *(dot(px(x), top_y - 4, BLUE) for x in coast),
        *(dot(px(x), top_y - 4, TEAL) for x in hidden),
        *(dot(px(x), lower_y - 4, TEAL) for x in hidden),
        label(coast_centre, top_y + 30, coast_label, "note", "middle"),
        label(cliff_x, top_y - 98, "Fixed cliff", "small", "middle"),
        label(lift_centre, top_y + 30, "Hidden lift pair", "note", "middle"),
        label(px(proposed), 464, "Proposed edge", "small", "start"),
        label(px(accepted), 434, "R13 edge", "small", "start"),
        label(lift_centre, lower_y + 25, "Lower dock trial", "note", "middle"),
        rail(
            f"M {px(hidden[-1]) + 28} {top_y} V {lower_y} "
            f"M {px(hidden[-1]) + 24} {top_y} h 8 M {px(hidden[-1]) + 24} {lower_y} h 8",
            TEAL,
            1.2,
        ),
        label(px(hidden[-1]) + 36, (top_y + lower_y) // 2 + 4, f"{abs(lower):g} mm", "small"),
        label(
            439,
            614,
            f"The wider edge uses {increase:g} mm of viewing-well width along this portion.",
            "note",
        ),
        label(439, 642, "Test the framing within the existing support footprint.", "small"),
        label(439, 662, "Turnout throats and lower routes require a separate fit.", "small"),
    ]
    return "".join(text)


def coastal_shelf_svg(study: dict, *, single: bool) -> str:
    option_id = "east-coastal-shelf-500-single" if single else "east-coastal-shelf-500"
    option = next(option for option in study["options"] if option["id"] == option_id)
    title = "Maryport R13 · single-track coast" if single else "Maryport R13 · east coastal shelf"
    subtitle = (
        "A single seafront track gives 60 mm more shore space on the same 500 mm shelf"
        if single
        else "A 50 mm local widening makes more room between the seafront track and the new edge"
    )
    caption = (
        "One visible road hugs the cliff and leaves room for more shoreline. The lift keeps both hidden roads."
        if single
        else "The visible pair sits in front of the fixed cliff. The straight pair behind it reserves space for the lift."
    )
    return document(
        1188,
        760,
        title,
        subtitle,
        plan(study, option, 36, "East-wall proposal", caption)
        + shore_section(option["section"])
        + label(
            45,
            728,
            "Ochre · extra shelf   Blue · seafront route   Green · hidden lift   Grey · accepted R13",
            "small",
        ),
        description="An east-wall shelf trial showing the 50 mm edge extension and a section through the seafront route, cliff and lift.",
    )
