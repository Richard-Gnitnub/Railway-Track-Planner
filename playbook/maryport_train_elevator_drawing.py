"""Room plan and docked states for the Maryport full-train lift."""

from collections.abc import Callable, Sequence

from illustrations import COPPER, TEAL, document, label, panel, rail

BLUE = "#345e86"
BASE = "#6e7b72"
ACTIVE = "#16695f"
GUIDE = "#927755"

type Project = Callable[[Sequence[float]], tuple[float, float]]


def path(points: Sequence[Sequence[float]], project: Project) -> str:
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in map(project, points))


def fill(
    points: Sequence[Sequence[float]], project: Project, colour: str, edge: str = "none"
) -> str:
    return f'<path d="{path(points, project)} Z" fill="{colour}" stroke="{edge}" stroke-width="1"/>'


def room_plan(study: dict) -> str:
    features = study["features"]
    deck, stage, guide = (study[key] for key in ("deck", "stage", "guide"))
    scale = 0.166
    depth = max(y for _, y in features["ROOM"])

    def project(point: Sequence[float]) -> tuple[float, float]:
        return 65 + point[0] * scale, 186 + (depth - point[1]) * scale

    parts = [
        panel(36, 115, 518, 708),
        label(59, 151, "R13 room and new lift footprint", "heading"),
        label(59, 172, "North up · both departures use the north landing", "small"),
        fill(features["ROOM"], project, "#faf8ee", "#9eaa9c"),
        fill(features["FIXED-BOARD"], project, "#eaece0"),
        fill(features["NE-LIFT-OUT"], project, "#d7dfcf"),
        fill(features["NE-DOOR-SWING"], project, "#eed8c5", "#b98569"),
        *(rail(path(points, project), BASE, 0.9) for points in study["tracks"].values()),
        fill(guide["polygon"], project, "#eddfc9", GUIDE),
        fill(deck["polygon"], project, "#bcdcc7", TEAL),
        fill(stage["polygon"], project, "#d4e4ed", BLUE),
        *(fill(post["polygon"], project, GUIDE) for post in guide["posts"]),
        rail(
            path(((deck["x_mm"], deck["south_mm"]), (deck["x_mm"], deck["north_mm"])), project),
            TEAL,
            2.5,
        ),
        rail(
            path(((stage["x_mm"], stage["south_mm"]), (stage["x_mm"], stage["north_mm"])), project),
            BLUE,
            2.5,
        ),
    ]
    sx, sy = project((stage["x_mm"], stage["north_mm"] - 420))
    parts.append(label(round(sx + 24), round(sy), "Upper and lower staging", "small"))
    gx, gy = project((deck["x_mm"], deck["south_mm"] + 410))
    parts.append(label(round(gx - 24), round(gy), "Moving deck", "small", "end"))
    jx, jy = project((deck["x_mm"], deck["north_mm"]))
    parts.append(rail(f"M {jx - 8:.1f} {jy:.1f} h 16", COPPER, 2.4))
    parts.append(label(round(jx + 22), round(jy + 4), "Indexed landing", "small"))
    bx, by = project((0, 0))
    parts.extend(
        (
            rail(
                f"M {bx:.1f} {by + 22:.1f} h 83 M {bx:.1f} {by + 18:.1f} v 8 "
                f"M {bx + 83:.1f} {by + 18:.1f} v 8",
                BASE,
                1,
            ),
            label(round(bx + 91), round(by + 26), "500 mm", "small"),
            label(59, 790, "Grey · fixed R13    Ochre · guide and trial uprights", "small"),
            label(59, 810, "Green · moving deck    Blue · stacked fixed roads", "small"),
        )
    )
    return "".join(parts)


def dock_state(study: dict, top: int, at_upper: bool) -> str:
    deck, stage = (study[key] for key in ("deck", "stage"))
    upper = study["levels"]["upper_mm"]
    lower = study["levels"]["lower_mm"]
    default = study["defaults"]
    shift = deck["south_mm"]
    x_start, length_scale = 620, 0.171

    def y_at(level: float) -> float:
        return top + 73 - level * 0.30

    def x_at(station: float) -> float:
        return x_start + (station - shift) * length_scale

    x0, x1 = x_at(deck["south_mm"]), x_at(deck["north_mm"])
    n0, n1 = x_at(stage["south_mm"]), x_at(stage["north_mm"])
    y0, y1 = y_at(upper), y_at(lower)
    live = y0 if at_upper else y1
    inactive = y1 if at_upper else y0
    title = "Upper landing locked" if at_upper else "Lower landing locked"
    inactive_name = "Lower approach protected" if at_upper else "Upper approach protected"
    r13_y = y_at(0)
    overlap = min(deck["length_mm"], study["clearance"]["deck_over_shelf_length_mm"])
    x_shelf_end = x_at(deck["south_mm"] + overlap)
    underside = y_at(-default["board_mm"])
    train_x = x0 + deck["reserve_mm"] * length_scale
    train_w = default["train_mm"] * length_scale
    return "".join(
        (
            panel(574, top, 534, 267),
            label(598, top + 37, title, "heading"),
            label(598, top + 57, "Full coupled train stays on one level deck", "small"),
            rail(f"M {x0:.1f} {r13_y:.1f} H {x_shelf_end:.1f}", BASE, 1.5),
            rail(f"M {x0:.1f} {underside:.1f} H {x_shelf_end:.1f}", "#a29480", 1.2, dash="4 3"),
            label(round(x_shelf_end + 10), round(r13_y + 4), "R13 shelf over south end", "small"),
            rail(f"M {x0:.1f} {y0 - 13:.1f} V {y1 + 13:.1f}", GUIDE, 1.1, dash="4 4"),
            rail(f"M {x1:.1f} {y0 - 13:.1f} V {y1 + 13:.1f}", GUIDE, 1.1, dash="4 4"),
            rail(f"M {n0:.1f} {inactive:.1f} H {n1:.1f}", BASE, 1.8),
            rail(f"M {n0:.1f} {live:.1f} H {n1:.1f}", BLUE, 3.0),
            rail(f"M {x0:.1f} {live:.1f} H {x1:.1f}", ACTIVE, 4.2),
            rail(f"M {n0 + 6:.1f} {inactive - 7:.1f} v 14", COPPER, 2.4),
            f'<rect x="{train_x:.1f}" y="{live - 20:.1f}" width="{train_w:.1f}" height="15" '
            f'rx="5" fill="{ACTIVE}" opacity=".85"/>',
            label(round((n0 + n1) / 2), round(live - 8), "Open rail approach", "small", "middle"),
            label(round((n0 + n1) / 2), round(inactive - 8), inactive_name, "small", "middle"),
            label(598, top + 253, "South end remains closed", "small"),
            label(1084, top + 253, "Train reverses to depart north", "small", "end"),
        )
    )


def study_svg(study: dict) -> str:
    deck = study["deck"]
    levels = study["levels"]
    default = study["defaults"]
    clearance = study["clearance"]
    facts = "".join(
        (
            panel(574, 669, 534, 154),
            label(598, 704, f"{levels['travel_mm']:.0f} mm vertical travel", "heading"),
            label(
                598,
                730,
                f"{deck['usable_mm']:,.0f} mm usable deck · {default['train_mm']:,.1f} mm trial train",
                "note",
            ),
            label(
                598,
                753,
                f"{clearance['upper_under_shelf_mm']:.0f} mm nominal upper clearance beneath R13",
                "note",
            ),
            label(
                598,
                779,
                f"Trial heights · upper {levels['upper_mm']:g} mm · lower {levels['lower_mm']:g} mm relative to R13",
                "small",
            ),
            label(598, 801, "Guide and shelf dimensions require a site survey.", "small"),
        )
    )
    return document(
        1144,
        854,
        "Maryport R13 · full-train elevator",
        "Independent two-level staging · one fixed rail approach at each landing",
        room_plan(study) + dock_state(study, 115, True) + dock_state(study, 392, False) + facts,
        description=(
            "Room plan with a same-end train lift and its vertically stacked stage roads, beside "
            "matched side elevations of the tray locked at each landing. The other rail approach "
            "is protected in each position."
        ),
    )
