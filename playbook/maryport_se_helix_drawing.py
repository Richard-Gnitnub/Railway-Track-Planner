"""Draw comparable plans and profiles for the Maryport south-east oval."""

from collections.abc import Callable, Sequence

from illustrations import COPPER, LINE, TEAL, document, dot, label, panel, rail

BLUE = "#345d87"
BOARD_LINE = "#957c67"
FIXED_TRACK = "#6e7b72"
PLAN_SCALE = 0.108
CARD_WIDTH = 418
SHEET_WIDTH = 1360
PROFILE_START = -6500
PROFILE_END = 17500
PROFILE_BASE = 25
PROFILE_BOTTOM = -465

PointMap = Callable[[Sequence[float]], tuple[float, float]]


def path(points: Sequence[Sequence[float]], project: PointMap) -> str:
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in map(project, points))


def filled(
    points: Sequence[Sequence[float]], project: PointMap, fill: str, edge: str = "none"
) -> str:
    return f'<path d="{path(points, project)} Z" fill="{fill}" stroke="{edge}" stroke-width="1"/>'


def capsule(cx: float, cy: float, half: float, radius: float) -> str:
    left, right = cx - radius, cx + radius
    top, bottom = cy - half, cy + half
    return (
        f"M {left:.2f} {top:.2f} V {bottom:.2f} A {radius:.2f} {radius:.2f} 0 0 0 "
        f"{right:.2f} {bottom:.2f} V {top:.2f} A {radius:.2f} {radius:.2f} 0 0 0 "
        f"{left:.2f} {top:.2f} Z"
    )


def plan_view(trial: dict, option: dict, left: int, check: list, key: str) -> str:
    features = trial["features"]
    room_width = max(point[0] for point in features["ROOM"])
    room_depth = max(point[1] for point in features["ROOM"])
    map_left = left + (CARD_WIDTH - room_width * PLAN_SCALE) / 2

    def coordinates(point: Sequence[float]) -> tuple[float, float]:
        return map_left + point[0] * PLAN_SCALE, 196 + (room_depth - point[1]) * PLAN_SCALE

    # The oval edge is 50 mm from the south and east walls. Its long axis is north-south.
    short, long = trial["shape"]
    cx, cy = coordinates((room_width - 50 - short / 2, 50 + long / 2))
    half = (long - short) * PLAN_SCALE / 2
    radius = short * PLAN_SCALE / 2
    outline = capsule(cx, cy, half, radius)
    opening = capsule(cx, cy, half, radius - 2 * trial["clearance_model"]["deck_half"] * PLAN_SCALE)
    result = [
        filled(features["ROOM"], coordinates, "#faf8ef", "#a3b0a0"),
        filled(features["FIXED-BOARD"], coordinates, "#e9ede1"),
        filled(features["NE-LIFT-OUT"], coordinates, "#d4dfcd"),
        filled(features["NE-DOOR-SWING"], coordinates, "#e9d2be", "#bc896d"),
        filled(features["PLATFORM"], coordinates, "#d8ceb4"),
        rail(path(features["FASCIA"], coordinates), "#a9b3a7", 1.0),
        f'<path d="{outline} {opening}" fill="#b2d5c3" fill-rule="evenodd" opacity=".85"/>',
        *(rail(path(points, coordinates), FIXED_TRACK, 0.9) for points in trial["tracks"].values()),
        rail(path([point for point in option["core"] if point[2] <= 4510], coordinates), TEAL, 2.3),
        rail(path(option["upper"], coordinates), COPPER, 2.45),
        rail(path(option["lower"], coordinates), BLUE, 2.45),
    ]
    for position, colour in (
        (option["upper_start"], COPPER),
        (option["mouth_xy"], TEAL),
        (option["lower_stage_end"], BLUE),
    ):
        x, y = coordinates(position)
        result.append(dot(round(x), round(y), colour, 4))
    x, y = coordinates(check)
    result.append(
        f'<circle cx="{x:.2f}" cy="{y:.2f}" r="7.0" fill="none" stroke="{COPPER}" stroke-width="2"/>'
    )
    ux, uy = coordinates(option["upper_start"])
    if key == "live":
        result.append(label(round(ux - 10), round(uy + 4), "Up takeoff", "small", "end"))
    else:
        title = "Upper staging" if key == "cassette" else "Down takeoff"
        result.append(label(round(ux - 9), round(uy + 9), title, "small", "end"))
    lx, ly = coordinates(option["lower_stage_end"])
    if key == "wall":
        result.append(label(round(lx - 13), round(ly + 68), "Lower staging", "small", "end"))
    else:
        result.append(label(round(lx + 10), round(ly + 4), "Lower staging", "small"))
    return "".join(result)


def profile_view(option: dict, left: int, board: float, point: list) -> str:
    chart_left = left + 49
    chart_right = left + CARD_WIDTH - 24
    top, bottom = 611, 729

    def chart(station: float, height: float) -> tuple[float, float]:
        x = chart_left + (station - PROFILE_START) / (PROFILE_END - PROFILE_START) * (
            chart_right - chart_left
        )
        y = top + (PROFILE_BASE - height) / (PROFILE_BASE - PROFILE_BOTTOM) * (bottom - top)
        return x, y

    def coordinates(row: Sequence[float]) -> tuple[float, float]:
        return chart(row[2], row[3])

    result = [label(left + 22, 590, "Railhead profile relative to R13 (mm)", "label")]
    for height in (0, -100, -200, -300, -400):
        _, y = chart(0, height)
        result.extend(
            (
                rail(
                    f"M {chart_left} {y:.2f} H {chart_right}",
                    FIXED_TRACK if height == 0 else LINE,
                    0.9,
                ),
                label(chart_left - 7, round(y + 4), str(height), "small", "end"),
            )
        )
    for distance in (0, 4500, 9000, 13500):
        x, _ = chart(distance, 0)
        result.extend(
            (
                rail(f"M {x:.2f} {top} V {bottom}", LINE, 1, dash="4 4"),
                label(round(x), 745, f"{distance / 1000:g}", "small", "middle"),
            )
        )
    result.append(label(chart_right, 745, "m", "small", "end"))
    _, shelf_y = chart(0, -board)
    for item in (*option["upper_board"], *option["board"]):
        begin, end = item["range"]
        x0, _ = chart(begin, -board)
        x1, _ = chart(end, -board)
        result.append(rail(f"M {x0:.2f} {shelf_y:.2f} H {x1:.2f}", BOARD_LINE, 2.4, dash="4 3"))
    for key, colour in (("upper", COPPER), ("core", TEAL), ("lower", BLUE)):
        result.append(rail(path(option[key], coordinates), colour, 2.25))
    x, y = coordinates(point)
    result.extend(
        (
            rail(f"M {x:.2f} {y:.2f} V {shelf_y:.2f}", COPPER, 1.6),
            dot(round(x), round(y), COPPER, 3),
        )
    )
    return "".join(result)


def cassette_comparison(trial: dict, board: float, required: float) -> str:
    parts = [
        panel(36, 906, 1288, 158),
        label(58, 939, "Cassette feed clearance options", "heading"),
        label(58, 960, "Margin after stock height and vertical allowance", "small"),
    ]
    for index, variant in enumerate(trial["cassette_options"].values()):
        x = 58 + index * 315
        route = variant.get("route", trial["options"]["cassette"])
        shelf = -max(contact["max_z"] for contact in route["board"]) - board
        interdeck = (
            min(contact["pitch"] for contact in route["local"].values()) - variant["stack_mm"]
        )
        margin = min(shelf, interdeck) - required
        east_west, north_south = variant["footprint_mm"]
        parts.extend(
            (
                label(x, 991, variant["label"], "label"),
                label(
                    x,
                    1014,
                    f"{variant['pitch_mm']:g} mm pitch · {variant['grade_percent']:.2f}% · "
                    f"{variant['stack_mm']:g} mm stack",
                    "small",
                ),
                label(x, 1037, f"{north_south:,.0f} × {east_west:,.0f} mm deck", "small"),
                label(x + 282, 1037, f"{margin:+.1f} mm", "label", "end"),
            )
        )
    return "".join(parts)


def study_svg(trial: dict) -> str:
    defaults = trial["defaults"]
    board = defaults["board_mm"]
    stack = defaults["stack_mm"]
    stock = defaults["stock_mm"]
    reserve = defaults["reserve_mm"]
    cards = (
        ("cassette", "Separate cassette feed", "Conditional clearance pass"),
        ("live", "Short Up-main approach", "Fails under the existing shelf"),
        ("wall", "Long Down-main approach", "Requires a continuous clear corridor"),
    )
    parts = []
    for index, (key, title, outcome) in enumerate(cards):
        left = 36 + index * 435
        choice = trial["options"][key]
        overhead = max(choice["board"], key=lambda item: item["max_z"])
        existing = -overhead["max_z"] - board
        new_deck = min(item["pitch"] for item in choice["local"].values()) - stack
        if key == "cassette":
            outcome += f" · {min(existing, new_deck) - stock - reserve:+.1f} mm"
        parts.extend(
            (
                panel(left, 112, CARD_WIDTH, 707),
                label(left + 22, 149, title, "heading"),
                label(left + 22, 174, outcome, "note"),
                plan_view(trial, choice, left, overhead["point"], key),
                profile_view(choice, left, board, overhead["point"]),
                label(left + 22, 774, "Clear below R13 shelf", "small"),
                label(left + CARD_WIDTH - 24, 774, f"{existing:.2f} mm", "label", "end"),
                label(left + 22, 798, "Tightest new-deck clearance", "small"),
                label(left + CARD_WIDTH - 24, 798, f"{new_deck:.1f} mm", "label", "end"),
            )
        )
    for x, title, colour in (
        (39, "R13 track", FIXED_TRACK),
        (180, "Upper lead", COPPER),
        (333, "R600 oval", TEAL),
        (474, "Lower lead", BLUE),
        (620, "Assumed R13 underside over route", BOARD_LINE),
    ):
        parts.extend(
            (
                rail(f"M {x} 849 h 25", colour, 2.3, dash="4 3" if colour == BOARD_LINE else ""),
                label(x + 34, 854, title, "small"),
            )
        )
    parts.extend(
        (
            '<circle cx="994" cy="849" r="5.5" fill="none" stroke="#a64b2e" stroke-width="1.6"/>',
            label(1007, 854, "Limiting R13 shelf overlap", "small"),
            label(
                39,
                884,
                f"Trial · {stock:g} mm stock + {reserve:g} mm allowance · "
                f"{board:g} mm R13 underside · {stack:g} mm new deck stack · identical plan scales",
                "small",
            ),
        )
    )
    return document(
        SHEET_WIDTH,
        1086,
        "Maryport R13 · south-east oval approaches",
        "R600 oval running north–south · 270 mm core rise at 2% · three upper approaches",
        "".join(parts) + cassette_comparison(trial, board, stock + reserve),
        description=(
            "Matched Maryport room plans and developed railhead profiles for a separate cassette "
            "feed, an east Up-main approach and a long wall-side Down-main approach. The fixed "
            "railway is grey, the upper lead is copper, the helix is green and the lower lead "
            "is blue. A comparison below the plans shows the clearance gains for a shallower "
            "deck stack and greater pitch on the original or lengthened cassette oval."
        ),
    )
