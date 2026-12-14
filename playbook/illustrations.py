"""Generate the original planning schematics with the Python standard library."""

from html import escape
from math import atan, cos, degrees, hypot, pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
INK = "#20342f"
MUTED = "#42564d"
TEAL = "#11665c"
COPPER = "#a64b2e"
PALE = "#f8f5ec"
WHITE = "#fffdf6"
LINE = "#dbdfd0"

_STYLES = """
    text {font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif; fill: #20342f}
    .title {font-size: 40px; font-weight: 700; letter-spacing: -1px}
    .subtitle {font-size: 18px; fill: #42564d}
    .heading {font-size: 23px; font-weight: 700}
    .label {font-size: 17px; font-weight: 600}
    .note {font-size: 15px; fill: #42564d}
    .small {font-size: 13px; fill: #42564d}
"""


def label(x: int, y: int, text: str, style: str = "label", anchor: str = "start") -> str:
    return f'<text x="{x}" y="{y}" class="{style}" text-anchor="{anchor}">{escape(text)}</text>'


def rail(d: str, colour: str = INK, width: float = 4.2, *, dash: str = "") -> str:
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round"{dashed}/>'
    )


def dot(x: int, y: int, colour: str = TEAL, radius: int = 5) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{colour}"/>'


def panel(x: int, y: int, width: int, height: int, fill: str = WHITE) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="16" '
        f'fill="{fill}" stroke="{LINE}"/>'
    )


def group(x: int, y: int, body: str) -> str:
    return f'<g transform="translate({x} {y})">{body}</g>'


def arrow(d: str, colour: str = TEAL) -> str:
    return (
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2.2" '
        'stroke-linecap="round" marker-end="url(#arrow)"/>'
    )


def write(name: str, width: int, height: int, title: str, subtitle: str, body: str) -> None:
    (ASSETS / name).write_text(document(width, height, title, subtitle, body), encoding="utf-8")


def document(
    width: int, height: int, title: str, subtitle: str, body: str, *, description: str = ""
) -> str:
    description = (
        description or f"{title}. {subtitle} Original schematic without construction dimensions."
    )
    return "\n".join(
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
            'aria-labelledby="title description">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="description">{escape(description)}</desc>',
            f"<style>{_STYLES}</style>",
            '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
            'markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 Z" '
            'fill="context-stroke"/></marker></defs>',
            f'<rect width="{width}" height="{height}" fill="{PALE}"/>',
            label(44, 58, title, "title"),
            label(45, 87, subtitle, "subtitle"),
            body,
            "</svg>",
            "",
        )
    )


def anatomy() -> None:
    plan = "".join(
        (
            panel(0, 0, 1112, 282),
            label(27, 39, "Routes and design datums", "heading"),
            label(27, 64, "Viewed from the toe towards the crossing", "note"),
            rail("M 55 169 H 1040", INK, 5),
            rail("M 55 169 H 225 C 322 169 376 159 444 146 S 650 103 770 80 L 933 49", TEAL, 4.4),
            rail("M 225 176 V 215 M 400 163 V 215 M 676 100 V 215", "#9fab9c", 1.3, dash="4 5"),
            dot(225, 169),
            label(225, 237, "Switch toe", anchor="middle"),
            label(400, 237, "Switch heel datum", anchor="middle"),
            label(676, 237, "Crossing region", anchor="middle"),
            label(85, 196, "Common"),
            label(1040, 195, "Main route", anchor="end"),
            label(1058, 80, "Left-hand branch", anchor="end"),
            label(446, 92, "Closure / turnout curve", "note"),
            arrow("M 73 252 H 146"),
            label(156, 258, "Facing travel", "note"),
        )
    )
    switch = "".join(
        (
            panel(0, 0, 1112, 236),
            label(27, 39, "Switch and closure rails", "heading"),
            label(
                27, 63, "Two fixed stock rails sit outside the moving blades at the toe.", "note"
            ),
            rail("M 78 116 H 221 C 380 115 600 99 833 75", INK, 4.5),
            rail("M 78 164 H 833", INK, 4.5),
            rail("M 222 117 C 272 120 344 126 463 126", TEAL, 3.7),
            rail("M 222 163 C 288 163 370 155 463 150", TEAL, 3.7),
            rail("M 463 126 H 738 M 463 150 C 550 145 616 139 730 132", COPPER, 3.7),
            rail("M 159 163 L 146 196 H 109", MUTED, 1.15),
            label(101, 202, "Stock rail", "note", "end"),
            rail("M 327 159 L 307 195 H 343", TEAL, 1.15),
            label(350, 201, "Switch rail / blade", "note"),
            rail("M 668 126 V 194 H 693", COPPER, 1.15),
            label(700, 200, "Closure rails", "note"),
            label(1081, 223, "Positions and gaps exaggerated", "small", "end"),
        )
    )
    crossing = "".join(
        (
            panel(0, 0, 1112, 297),
            label(27, 39, "Common crossing detail", "heading"),
            label(27, 64, "Simplified gauge faces at the vee", "note"),
            rail("M 222 146 L 527 207 L 882 207", "#9aab9e", 2.7),
            rail("M 225 240 L 492 191 L 528 181 L 882 114", "#9aab9e", 2.7),
            rail("M 276 159 L 327 175 L 442 181 L 481 184 L 521 183 L 552 174 L 588 164", TEAL, 4),
            rail("M 299 219 L 348 214 L 443 214 L 494 213 L 549 223 L 578 230", TEAL, 4),
            rail("M 388 175.86 L 700 232.02 M 389 219.96 L 704 163.26", COPPER, 1.4, dash="4 6"),
            '<path d="M 557 189.72 L 877 132.12 L 877 263.88 L 557 206.28 Z" fill="#e3e9dc"/>',
            rail("M 877 132.12 L 557 189.72 V 206.28 L 877 263.88", INK, 3),
            dot(511, 198, COPPER, 4),
            rail("M 511 197 V 91 H 538", COPPER, 1.4),
            label(545, 96, "Theoretical fine point", "note"),
            rail("M 557 198 L 619 116 H 671", MUTED, 1.3),
            label(678, 120, "Actual nose", "note"),
            rail("M 445 214 L 402 254 H 308", TEAL, 1.3),
            label(303, 259, "Wing rail", "note", "end"),
            rail("M 225 95 L 475 125 L 704 124", "#9aab9e", 2.7),
            rail("M 282 111 L 472 140 H 678 L 712 147", TEAL, 3.7),
            rail("M 325 118 L 268 91 H 148", TEAL, 1.3),
            label(143, 96, "Check rail", "note", "end"),
            label(
                1081, 273, "Gauge-face intersections shown as guides · schematic", "small", "end"
            ),
        )
    )
    write(
        "turnout-anatomy.svg",
        1200,
        995,
        "From switch toe to crossing",
        "Route topology, switch rails and a magnified V-crossing.",
        group(44, 111, plan) + group(44, 414, switch) + group(44, 671, crossing),
    )


def curving() -> None:
    cards = (
        (
            "Straight host",
            "Main road stays straight.",
            "M 24 208 H 334",
            "M 24 208 H 88 C 152 208 210 188 268 149 L 334 104",
        ),
        (
            "Similar flexure",
            "Both roads bend to the same side.",
            "M 24 208 H 88 C 172 208 256 192 334 151",
            "M 24 208 H 88 C 174 208 250 170 334 104",
        ),
        (
            "Contraflexure",
            "Host and branch diverge to opposite sides here.",
            "M 24 208 H 88 C 181 208 255 219 334 266",
            "M 24 208 H 88 C 163 208 240 178 334 138",
        ),
    )
    body = []
    for index, (title, desc, host, branch) in enumerate(cards):
        body.append(
            group(
                44 + 377 * index,
                115,
                "".join(
                    (
                        panel(0, 0, 358, 320),
                        label(22, 35, title, "heading"),
                        label(22, 62, desc, "small"),
                        rail(host, INK, 5),
                        rail(branch, TEAL, 4),
                        dot(88, 208),
                        label(88, 243, "Toe", "small", "middle"),
                        label(22, 301, "Dark line  main road", "small"),
                        label(336, 301, "Green line  turnout road", "small", "end"),
                    )
                ),
            )
        )
    body.append(label(44, 478, "Choose the host alignment, switch and crossing together.", "label"))
    body.append(
        label(
            44,
            507,
            "A crossing type also controls what the diverging road does at and beyond its fine-point station.",
            "note",
        )
    )
    write(
        "turnout-curving.svg",
        1200,
        536,
        "Curving the turnout",
        "Centre-line sketches share a toe and initial direction. Curves are illustrative.",
        "".join(body),
    )


def crossing_types() -> None:
    cards = (
        (
            "Regular",
            "Turnout curve ends before the fine-point station.",
            "M 26 160 H 80 C 138 160 191 147.46 240 134.72",
            "M 240 134.72 L 518 62.44",
            "Entry segment",
        ),
        (
            "Generic",
            "Turnout curve runs to the fine-point station.",
            "M 26 160 H 80 C 172 160 250 132.12 312 116",
            "M 312 116 L 518 62.44",
            "No entry straight",
        ),
        (
            "Curviform",
            "Turnout curve continues through the station.",
            "M 26 160 H 80 C 172 160 250 132.12 312 116 C 374 99.88 439 76 518 35",
            "",
            "Continues beyond",
        ),
        (
            "Parallel",
            "Return curve brings the roads alongside each other.",
            "M 26 160 H 80 C 138 160 191 147.46 240 134.72",
            "M 240 134.72 L 360 103.52 C 411 90.26 445 82 476 82 H 518",
            "Return curve after vee",
        ),
    )
    body = []
    for index, (title, desc, curved, second, note) in enumerate(cards):
        x, y = 44 + 566 * (index % 2), 116 + 259 * (index // 2)
        parts = [
            panel(0, 0, 546, 237),
            label(24, 34, title, "heading"),
            label(24, 58, desc, "note"),
            group(0, 41, rail("M 26 160 H 518", INK, 3.1)),
            group(0, 41, rail("M 312 40 V 177", COPPER, 1.3, dash="4 5")),
            group(0, 41, rail(curved, TEAL, 4.5)),
            label(304, 226, "Fine-point station", "small", "end"),
            label(521, 225, note, "small", "end"),
        ]
        if second:
            parts.append(group(0, 41, rail(second, "#619581", 4.0)))
        body.append(group(x, y, "".join(parts)))
    body.append(
        label(
            45,
            653,
            "Straight host shown throughout. On a curved host, an entry ‘straight’ can follow the host radius.",
            "note",
        )
    )
    write(
        "crossing-types.svg",
        1200,
        674,
        "Four V-crossing forms",
        "Original route sketches with the fine-point station marked. Angles and relative positions are schematic.",
        "".join(body),
    )


def configurations() -> None:
    panels = [
        (
            "Ordinary crossover",
            "One diagonal. Two turnouts of the same hand.",
            "".join(
                (
                    rail("M 28 103 H 518 M 28 171 H 518", INK, 4),
                    rail("M 104 171 C 210 171 321 103 430 103", TEAL, 4.5),
                    dot(104, 171),
                    dot(430, 103),
                    arrow("M 54 192 H 104"),
                    arrow("M 480 81 H 430"),
                    label(115, 197, "Toe A", "small"),
                    label(417, 86, "Toe B", "small", "end"),
                )
            ),
        ),
        (
            "Curved ordinary crossover",
            "Keep both host roads fixed; verify the diagonal joins.",
            "".join(
                (
                    rail(
                        "M 28 153 C 191.33 153 354.67 123 518 79 M 28 213 C 191.33 213 354.67 183 518 139",
                        INK,
                        4,
                    ),
                    rail("M 116.2 210.18 C 215 203.98 330 121.53 429.8 101.35", TEAL, 4.5),
                    dot(116, 210),
                    dot(430, 101),
                )
            ),
        ),
        (
            "Opposing, spaced pair",
            "Two diagonals with independent footprints.",
            "".join(
                (
                    rail("M 28 103 H 518 M 28 171 H 518", INK, 4),
                    rail("M 66 171 C 120 171 180 103 234 103", TEAL, 4.5),
                    rail("M 313 103 C 367 103 427 171 481 171", COPPER, 4.5),
                    dot(66, 171),
                    dot(234, 103),
                    dot(313, 103, COPPER),
                    dot(481, 171, COPPER),
                )
            ),
        ),
        (
            "Scissors crossover",
            "Opposing diagonals share a central diamond.",
            "".join(
                (
                    rail("M 28 101 H 518 M 28 172 H 518", INK, 4),
                    rail("M 70 172 C 151 172 203 155 273 137 S 409 101 475 101", TEAL, 4.5),
                    rail("M 70 101 C 151 101 203 118 273 137 S 409 172 475 172", COPPER, 4.5),
                    dot(70, 172),
                    dot(475, 101),
                    dot(70, 101, COPPER),
                    dot(475, 172, COPPER),
                    '<path d="M 273 123 L 291 137 L 273 151 L 255 137 Z" '
                    'fill="none" stroke="#20342f" stroke-width="1.5"/>',
                    rail("M 273 153 L 308 204 H 337", MUTED, 1.25),
                    label(345, 208, "Diamond", "small"),
                )
            ),
        ),
    ]
    cards = []
    for index, (title, desc, drawing) in enumerate(panels):
        cards.append(
            group(
                44 + 566 * (index % 2),
                114 + 243 * (index // 2),
                "".join(
                    (
                        panel(0, 0, 546, 223),
                        label(24, 35, title, "heading"),
                        label(24, 60, desc, "note"),
                        drawing,
                    )
                ),
            )
        )
    cards.append(
        label(
            44,
            614,
            "A diamond carries each diagonal through the crossing. It adds no selectable route between them.",
            "note",
        )
    )
    write(
        "crossover-configurations.svg",
        1200,
        636,
        "Ways to connect two running lines",
        "Trace the available train moves first. Pointwork footprints and curves are schematic.",
        "".join(cards),
    )


def track_slew() -> None:
    run_mm = 320
    offset_mm = 10
    start_x, end_x = 90, 1018
    base_y, rise = 248, 104

    def plot_x(station_mm: int) -> float:
        return start_x + (end_x - start_x) * station_mm / run_mm

    body = [
        panel(0, 0, 1112, 335),
        rail(f"M 36 {base_y} H 1076 M 36 {base_y - rise} H 1076", LINE, 1.3, dash="4 5"),
        rail(f"M 36 {base_y} H {start_x} M {end_x} {base_y - rise} H 1076", INK, 4),
        label(36, 236, "Near approach", "note"),
        label(1076, 109, "Far approach", "note", "end"),
        label(1076, 133, f"+{offset_mm} mm", "note", "end"),
        label(1076, 236, "0 mm", "note", "end"),
    ]
    for station in (0, 80, 240, run_mm):
        x = round(plot_x(station))
        body.extend(
            (
                rail(f"M {x} 91 V 270", LINE, 1.3, dash="4 5"),
                label(x, 292, f"{station}", "note", "middle"),
            )
        )
    for length, colour, dash, legend_x in (
        (run_mm, TEAL, "", 94),
        (run_mm // 2, COPPER, "8 6", 570),
    ):
        start = (run_mm - length) // 2
        points = []
        for station in range(0, run_mm + 1, 4):
            fraction = min(1.0, max(0.0, (station - start) / length))
            y = base_y - rise * (1 - cos(pi * fraction)) / 2
            points.append(f"{plot_x(station):.2f},{y:.2f}")
        minimum_radius = 2 * length**2 / (pi**2 * offset_mm)
        body.extend(
            (
                rail(f"M {legend_x - 58} 37 H {legend_x - 12}", colour, 4, dash=dash),
                label(
                    legend_x,
                    43,
                    f"{length} mm slew · min. radius ≈ {minimum_radius:,.0f} mm",
                    "note",
                ),
                rail("M " + " L ".join(points), colour, 4, dash=dash),
                dot(round(plot_x(start)), base_y, colour),
                dot(round(plot_x(start + length)), base_y - rise, colour),
            )
        )
    body.append(label(554, 317, "Distance along approach direction (mm)", "small", "middle"))
    write(
        "track-slew.svg",
        1200,
        471,
        "Same 10 mm slew, different radii",
        "Both centre-lines meet the same fixed approaches and headings. Sideways offset exaggerated.",
        group(44, 111, "".join(body)),
    )


def timber_equalising() -> None:
    ratio = 7.10
    vee_angle = degrees(atan(1 / ratio))
    half_angle = vee_angle / 2
    cards = (
        ("Square-on", 0.0, "Square to the main leg"),
        ("Equalised at the vee", half_angle, f"{half_angle:.1f}° off square to each leg"),
        ("Angled-on", vee_angle, "Square to the turnout leg"),
    )
    body = []
    for index, (title, skew, note) in enumerate(cards):
        body.append(
            group(
                44 + 377 * index,
                112,
                "".join(
                    (
                        panel(0, 0, 358, 207),
                        label(22, 35, title, "heading"),
                        label(22, 60, f"{skew:.1f}° from square-on", "note"),
                        '<rect x="177" y="77" width="13" height="92" rx="3" '
                        f'fill="#ead0ba" stroke="{COPPER}" stroke-width="1.6" '
                        f'transform="rotate({-skew:.5f} 183.5 123)"/>',
                        rail("M 31 139 H 324", INK, 3),
                        rail(f"M 31 139 L 324 {139 - (324 - 31) / ratio:.4f}", TEAL, 3),
                        label(22, 189, note, "label"),
                    )
                ),
            )
        )
    body.extend(
        (
            rail("M 46 355 H 77", INK, 3),
            label(87, 360, "Main leg", "note"),
            rail("M 186 355 H 217", TEAL, 3),
            label(227, 360, "Turnout leg", "note"),
            rail("M 348 355 H 379", COPPER, 4),
            label(389, 360, "Timber axis", "note"),
        )
    )
    write(
        "timbering-equalising.svg",
        1200,
        383,
        "What equalising a timber angle means",
        f"Straight 1:{ratio:.2f} RAM vee with an {vee_angle:.1f}° included angle.",
        "".join(body),
    )


def diamond_crossing() -> None:
    centre_x, centre_y = 556, 204
    half_gauge, slope = 38, 0.42
    upper, lower = centre_y - half_gauge, centre_y + half_gauge
    diagonal_offset = half_gauge * hypot(1, slope)
    left, right = 320, 792

    def diagonal_y(x: int, offset: float) -> float:
        return centre_y - slope * (x - centre_x) + offset

    def intersection_x(y: int, offset: float) -> int:
        return round(centre_x + (centre_y + offset - y) / slope)

    left_vee = intersection_x(lower, -diagonal_offset)
    right_vee = intersection_x(upper, diagonal_offset)
    upper_k = intersection_x(upper, -diagonal_offset)
    lower_k = intersection_x(lower, diagonal_offset)
    body = [
        panel(0, 0, 1112, 377),
        rail(f"M 70 {upper} H 1042 M 70 {lower} H 1042", INK, 3.7),
        label(70, 148, "Road 1", "note"),
        label(815, 49, "Road 2", "note"),
    ]
    for offset in (-diagonal_offset, diagonal_offset):
        body.append(
            rail(
                f"M {left} {diagonal_y(left, offset):.2f} "
                f"L {right} {diagonal_y(right, offset):.2f}",
                TEAL,
                3.7,
            )
        )
    body.extend(
        (
            dot(left_vee, lower, COPPER, 6),
            dot(right_vee, upper, COPPER, 6),
            dot(upper_k, upper, INK, 6),
            dot(lower_k, lower, INK, 6),
            rail(f"M {left_vee} {lower} L 299 289 H 160", COPPER, 1.4),
            label(150, 294, "V-crossing", anchor="end"),
            rail(f"M {right_vee} {upper} L 808 117 H 911", COPPER, 1.4),
            label(923, 122, "V-crossing"),
            rail(f"M {upper_k} {upper} V 123", MUTED, 1.4),
            label(upper_k, 110, "K-crossing", anchor="middle"),
            rail(f"M {lower_k} {lower} V 280", MUTED, 1.4),
            label(lower_k, 301, "K-crossing", anchor="middle"),
        )
    )
    write(
        "diamond-crossing.svg",
        1200,
        512,
        "Where the four diamond crossings sit",
        "Gauge lines shown in plan. Two roads continue through one another.",
        group(44, 111, "".join(body)),
    )


def crossing_gauges() -> None:
    vee, wing, check, running = 230, 313, 817, 900
    rail_heads = (
        (vee - 68, vee, "Vee", INK),
        (wing, wing + 68, "Wing rail", TEAL),
        (check - 68, check, "Check rail", TEAL),
        (running, running + 68, "Running rail", INK),
    )
    body = [panel(0, 0, 1112, 343)]
    for left, right, name, colour in rail_heads:
        body.extend(
            (
                f'<rect x="{left}" y="62" width="{right - left}" height="35" rx="3" fill="{colour}"/>',
                label((left + right) // 2, 47, name, anchor="middle"),
            )
        )
    for face, depth in ((vee, 308), (wing, 208), (check, 258), (running, 308)):
        body.append(rail(f"M {face} 101 V {depth}", "#a9b1a1", 1.2, dash="4 5"))

    spans = (
        (vee, wing, 158, "Crossing flangeway", COPPER),
        (check, running, 158, "Check-rail gap", COPPER),
        (wing, check, 208, "Check span", TEAL),
        (vee, check, 258, "Check gauge", INK),
        (vee, running, 308, "Track gauge", INK),
    )
    for start, end, y, name, colour in spans:
        body.extend(
            (
                rail(
                    f"M {start} {y} H {end} M {start} {y - 5} v 10 M {end} {y - 5} v 10",
                    colour,
                    1.8,
                ),
                label((start + end) // 2, y - 10, name, "note", "middle"),
            )
        )
    write(
        "crossing-gauges.svg",
        1200,
        478,
        "Five distances across one crossing road",
        "Railhead faces across a V-crossing. Gaps exaggerated for clarity.",
        group(44, 111, "".join(body)),
    )


def three_turnout_arrangements() -> None:
    cards = (
        (
            "One turnout",
            "Two berths share one approach.",
            "M 40 120 H 508 M 165 120 C 221 120 245 185 303 185 H 508",
            ((165, 120),),
            ((76, 106, "C · Staging"), (466, 106, "A · Berth"), (466, 171, "B · Berth")),
        ),
        (
            "Two turnouts",
            "Add a spur to one of the berth roads.",
            "M 40 120 H 508 M 165 120 C 212 120 220 174 281 174 H 508 "
            "M 329 174 C 376 174 380 222 440 222 H 508",
            ((165, 120), (329, 174)),
            (
                (76, 106, "C · Staging"),
                (466, 106, "A · Berth"),
                (466, 160, "B · Berth"),
                (455, 208, "S · Pilot spur"),
            ),
        ),
        (
            "Three turnouts · ladder",
            "Split the same side of the first fork twice.",
            "M 40 105 H 508 M 146 105 C 181 105 191 144 225 144 H 508 "
            "M 245 144 C 278 144 280 184 323 184 H 508 "
            "M 350 184 C 389 184 391 226 438 226 H 508",
            ((146, 105), (245, 144), (350, 184)),
            (
                (76, 91, "C · Staging"),
                (466, 91, "A · Berth"),
                (466, 130, "B · Berth"),
                (466, 170, "S1 · Spur"),
                (466, 212, "S2 · Spur"),
            ),
        ),
        (
            "Three turnouts · paired forks",
            "Split both arms of the first fork.",
            "M 40 105 H 508 M 146 105 C 189 105 204 171 250 171 H 508 "
            "M 305 105 C 348 105 364 140 412 140 H 508 "
            "M 305 171 C 348 171 364 214 412 214 H 508",
            ((146, 105), (305, 105), (305, 171)),
            (
                (76, 91, "C · Staging"),
                (486, 91, "A1"),
                (486, 126, "A2"),
                (486, 157, "B1"),
                (486, 200, "B2"),
            ),
        ),
        (
            "Run-round and spur",
            "Rejoin the two roads and keep a service spur.",
            "M 40 120 H 508 M 150 120 C 195 120 190 174 236 174 H 309 "
            "C 355 174 359 120 403 120 "
            "M 270 174 C 315 174 331 222 397 222 H 508",
            ((150, 120), (403, 120), (270, 174)),
            (
                (76, 106, "C · Approach"),
                (278, 106, "P · Standing road"),
                (479, 106, "H · Loco lead"),
                (208, 197, "R · Bypass"),
                (455, 208, "S · Spur"),
            ),
        ),
        (
            "Reverse-entry yard",
            "Draw into H, then reverse into the yard.",
            "M 40 104 H 508 M 266 104 C 223 104 225 151 180 151 H 40 "
            "M 180 151 C 146 151 150 188 116 188 H 40 "
            "M 116 188 C 84 188 92 226 68 226 H 40",
            ((266, 104), (180, 151), (116, 188)),
            (
                (76, 90, "C · Staging"),
                (458, 90, "H · Headshunt"),
                (50, 138, "Y1"),
                (50, 175, "Y2"),
                (50, 213, "Y3"),
            ),
        ),
    )
    parts = []
    for index, (title, description, track, turnouts, roads) in enumerate(cards):
        drawing = [
            panel(0, 0, 546, 252),
            label(24, 35, title, "heading"),
            label(24, 59, description, "note"),
            rail(track, INK, 3.8),
        ]
        for number, (x, y) in enumerate(turnouts, start=1):
            drawing.extend((dot(x, y), label(x, y - 14, f"T{number}", "small", "middle")))
        drawing.extend(label(x, y, name, "note", "middle") for x, y, name in roads)
        parts.append(group(44 + 566 * (index % 2), 113 + 270 * (index // 2), "".join(drawing)))
    write(
        "three-turnout-arrangements.svg",
        1200,
        929,
        "What can three turnouts do?",
        "Six original track arrangements. Dots mark turnouts. Track lengths are schematic.",
        "".join(parts),
    )


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    anatomy()
    curving()
    crossing_types()
    configurations()
    track_slew()
    timber_equalising()
    diamond_crossing()
    crossing_gauges()
    three_turnout_arrangements()
