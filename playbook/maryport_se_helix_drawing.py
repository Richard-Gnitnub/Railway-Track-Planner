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


def support_access_svg(trial: dict) -> str:
    """Show the proposed posts and the two ways to service the west staging road."""
    access = trial["access_study"]
    supports = trial["support_study"]
    longer = trial["cassette_options"]["longer"]
    features = trial["features"]
    staging, fixed, drawer = (access[name] for name in ("staging", "fixed", "drawer"))
    scale = 0.16

    def coordinates(point: Sequence[float]) -> tuple[float, float]:
        return 70 + point[0] * scale, 200 + (3340 - point[1]) * scale

    route = longer["route"]
    short, long = longer["footprint_mm"]
    hx, hy = coordinates((2750 - 50 - short / 2, 50 + long / 2))
    half = (long - short) * scale / 2
    outline = capsule(hx, hy, half, short * scale / 2)
    opening = capsule(hx, hy, half, (short / 2 - 2 * trial["clearance_model"]["deck_half"]) * scale)
    parts = [
        panel(36, 114, 538, 722),
        panel(594, 114, 540, 722),
        label(59, 150, "Support reservations and tray travel", "heading"),
        label(59, 176, "North up · coordinates from the west and south walls", "small"),
        filled(features["ROOM"], coordinates, "#faf8ef", "#a3b0a0"),
        filled(features["FIXED-BOARD"], coordinates, "#e9ede1"),
        filled(features["NE-LIFT-OUT"], coordinates, "#d4dfcd"),
        filled(features["NE-DOOR-SWING"], coordinates, "#e9d2be", "#bc896d"),
        rail(path(features["FASCIA"], coordinates), "#96a393", 1.2),
        f'<path d="{outline} {opening}" fill="#b2d5c3" fill-rule="evenodd" opacity=".9"/>',
        *(
            rail(path(points, coordinates), FIXED_TRACK, 0.85)
            for points in trial["tracks"].values()
        ),
        filled(drawer["sweep_polygon"], coordinates, "#dce8ee", "#91a9b8"),
        filled(drawer["open_polygon"], coordinates, "#bdcfdc", BLUE),
        rail(path(route["upper"], coordinates), COPPER, 2.5),
        rail(
            path([p for p in route["core"] if p[2] <= longer["core_run_mm"] / 3], coordinates),
            TEAL,
            2.4,
        ),
        rail(path(route["lower"], coordinates), BLUE, 2.5),
    ]
    for support in (*supports["supports"], *supports["feed_supports"]):
        parts.append(filled(support["footprint"], coordinates, "#dcb37f", "#795627"))
    rail_xy = (staging["start"][0], fixed["limiting_y"])
    fascia_xy = (fixed["limiting_fascia_x"], fixed["limiting_y"])
    rx, ry = coordinates(rail_xy)
    fx, _ = coordinates(fascia_xy)
    parts.extend(
        (
            rail(f"M {rx:.1f} {ry:.1f} H {fx:.1f}", "#234f7a", 1.9, dash="3 3"),
            dot(round(rx), round(ry), BLUE, 4),
            label(
                round((rx + fx) / 2),
                round(ry + 17),
                f"{fixed['reach_max_mm']:.0f} mm",
                "small",
                "middle",
            ),
            label(59, 768, "Grey · R13 track and shelf     Green · longer oval", "small"),
            label(59, 792, "Ochre · post footprint     Blue shading · tray travel", "small"),
            rail("M 60 813 h 80 M 60 809 v 8 M 140 809 v 8", FIXED_TRACK, 1),
            label(149, 817, "500 mm", "small"),
        )
    )

    parts.extend(
        (
            label(618, 150, "West staging access", "heading"),
            label(618, 176, "Schematic section at the deepest reach", "small"),
        )
    )
    fascia_x = fixed["limiting_fascia_x"]

    def sx(value: float) -> float:
        return 629 + value * 0.59

    top = 247
    rail_level = top - staging["railhead_mm"] * 0.49
    overhead = top + trial["defaults"]["board_mm"] * 0.49
    fx = sx(fascia_x)
    rx = sx(staging["start"][0])
    tray_centre = sx(staging["start"][0] + drawer["travel_mm"])
    width = drawer["width_mm"] * 0.59
    parts.extend(
        (
            f'<rect x="{sx(0):.1f}" y="{top}" width="{fx - sx(0):.1f}" height="{overhead - top:.1f}" '
            'fill="#dedfd1" stroke="#9ea994"/>',
            rail(f"M {sx(0):.1f} {top - 20} V {rail_level + 28:.1f}", FIXED_TRACK, 1.3),
            label(641, top - 12, "R13 railhead datum", "small"),
            label(round(fx), top - 12, "Aisle-side fascia", "small", "end"),
            rail(f"M {rx - width / 2:.1f} {rail_level + 6:.1f} h {width:.1f}", BLUE, 4),
            dot(round(rx), round(rail_level), BLUE, 4),
            rail(
                f"M {tray_centre - width / 2:.1f} {rail_level + 6:.1f} h {width:.1f}",
                BLUE,
                3,
                dash="4 3",
            ),
            dot(round(tray_centre), round(rail_level), BLUE, 4),
            rail(f"M {rx:.1f} {rail_level - 28:.1f} H {fx:.1f}", BLUE, 1.5, dash="4 3"),
            label(
                round((rx + fx) / 2),
                round(rail_level - 36),
                f"{fixed['reach_max_mm']:.0f} mm reach",
                "small",
                "middle",
            ),
            rail(f"M {rx:.1f} {rail_level + 34:.1f} H {tray_centre:.1f}", BLUE, 1.1, dash="4 3"),
            label(
                round((rx + tray_centre) / 2),
                round(rail_level + 52),
                f"{drawer['travel_mm']:.0f} mm tray travel",
                "small",
                "middle",
            ),
            label(round(rx), round(rail_level + 20), "Fixed rail", "small", "middle"),
            label(round(tray_centre), round(rail_level + 20), "Tray rail out", "small", "middle"),
            rail(
                f"M 1106 {overhead:.1f} V {rail_level:.1f} "
                f"M 1102 {overhead:.1f} h 8 M 1102 {rail_level:.1f} h 8",
                FIXED_TRACK,
                1,
            ),
            label(
                1097,
                round((overhead + rail_level) / 2),
                f"{abs(staging['railhead_mm']) - trial['defaults']['board_mm']:.0f} mm opening",
                "small",
                "end",
            ),
            label(618, 559, "Fixed road", "label"),
            label(
                618,
                587,
                f"{fixed['reach_min_mm']:.0f}–{fixed['reach_max_mm']:.0f} mm from fascia to track along the staging.",
                "note",
            ),
            label(
                618,
                610,
                f"Railhead {abs(staging['railhead_mm']):.0f} mm below R13 at the trial feed height.",
                "note",
            ),
            label(618, 655, "Drawer trial", "label"),
            label(
                618,
                683,
                f"{drawer['fascia_clearance_mm']:.0f} mm clearance behind the open tray.",
                "note",
            ),
            label(
                618,
                706,
                f"{drawer['with_support_corridor_mm']:.0f} mm projected beyond the tray to the feed posts.",
                "note",
            ),
            label(618, 757, "Confirm the open face, lowest brackets and existing frame.", "small"),
            label(618, 781, "Post sizes and tray travel describe model envelopes.", "small"),
            label(
                618, 805, "Survey actual floor access before locating permanent supports.", "small"
            ),
        )
    )
    return document(
        1170,
        860,
        "Maryport R13 · longer oval supports and staging",
        "95 mm pitch · 2.00% grade · 12 mm new deck stack · R13 fixed",
        "".join(parts),
        description=(
            "Room plan marking the longer south-east helix, proposed support footprints, "
            "lower staging and a tray stroke towards the aisle. A transverse section "
            "shows the existing shelf, lower railhead, reach and tray movement."
        ),
    )


def circular_access_svg(trial: dict) -> str:
    """Draw equivalent ground plans for the four south-east circle trials."""
    features = trial["features"]
    s = 0.078
    card_width = 292
    parts = []
    for i, case in enumerate(trial["circular_study"].values()):
        left = 31 + 304 * i
        map_left = left + (card_width - 2750 * s) / 2

        def coordinates(point: Sequence[float]) -> tuple[float, float]:
            return map_left + point[0] * s, 185 + (3340 - point[1]) * s

        cx, cy = coordinates(case["centre"])
        r1, r2 = case["inner_deck_radius"] * s, case["deck_radius"] * s
        centres = []
        for track in case["tracks"]:
            radius = track["radius"] * s
            centres.append(
                f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{radius:.2f}" fill="none" '
                f'stroke="{TEAL}" stroke-width="1.8"/>'
            )
        parts.extend(
            (
                panel(left, 109, card_width, 459),
                label(left + 14, 143, case["label"], "label"),
                label(left + 14, 165, f"Ø {2 * case['deck_radius']:,.0f} mm deck", "small"),
                filled(features["ROOM"], coordinates, "#faf8ef", "#a3b0a0"),
                filled(features["FIXED-BOARD"], coordinates, "#e9ede1"),
                filled(features["NE-LIFT-OUT"], coordinates, "#d4dfcd"),
                filled(features["NE-DOOR-SWING"], coordinates, "#e9d2be", "#bc896d"),
                rail(path(features["FASCIA"], coordinates), "#a5ae9e", 0.9),
                f'<path d="{capsule(cx, cy, 0, r2)} {capsule(cx, cy, 0, r1)}" '
                'fill="#b2d5c3" fill-rule="evenodd" opacity=".9"/>',
                *(
                    rail(path(points, coordinates), FIXED_TRACK, 0.7)
                    for points in trial["tracks"].values()
                ),
                *centres,
            )
        )
        for track in case["tracks"]:
            route = track["route"]
            for key, colour in (("upper", COPPER), ("lower", BLUE)):
                parts.append(rail(path(route[key], coordinates), colour, 1.6))
            for point, colour in ((route["mouth_xy"], COPPER), (route["lower_mouth_xy"], BLUE)):
                x, y = coordinates(point)
                parts.append(dot(round(x), round(y), colour, 3))
        for support in case["access"]["supports"]:
            parts.append(filled(support["footprint"], coordinates, "#dcb37f", "#795627"))
        grades = " / ".join(f"{track['grade_percent']:.2f}%" for track in case["tracks"])
        reach = max(
            (stage["far_side_reach_mm"] for stage in case["access"]["staging"]), default=None
        )
        reach_text = (
            f"{reach:.0f} mm to far side of stock"
            if reach is not None
            else "Fixed reach needs a stage fit"
        )
        tray_text = (
            "Draw-out screen passes"
            if case["drawer"]["clear"]
            else "Draw-out screen flags an obstruction"
        )
        parts.extend(
            (
                label(left + 14, 485, f"Core grade · {grades}", "label"),
                label(left + 14, 512, reach_text, "small"),
                label(left + 14, 537, tray_text, "small"),
            )
        )
    for x, colour, caption in (
        (38, FIXED_TRACK, "R13 track and shelf"),
        (243, COPPER, "Upper lead"),
        (389, TEAL, "Circle and track"),
        (569, BLUE, "Lower lead and staging"),
        (793, "#795627", "Trial post footprint"),
    ):
        parts.extend((rail(f"M {x} 594 h 24", colour, 2), label(x + 32, 599, caption, "small")))
    parts.append(
        label(
            38,
            624,
            "Matched north-up plans · 50 mm south setback · 50 mm east for the singles, 60 mm for the pair",
            "small",
        )
    )
    return document(
        1260,
        642,
        "Maryport R13 · circular helix access",
        "Four south-east trials · earlier circular grades and diameters · proposed lower leads and supports",
        "".join(parts),
        description=(
            "Four comparable Maryport room plans show the single-track R600, R750 and R950 circles "
            "and the R750/R810 twin-track circle. Existing track is grey, with proposed upper leads, "
            "lower staging and inboard support reservations."
        ),
    )
