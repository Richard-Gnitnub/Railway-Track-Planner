"""Generate the 270 mm single- and two-track helix drawings."""

from argparse import ArgumentParser
from dataclasses import dataclass
from html import escape
from math import isclose, pi

from futers_clearances import passing_gap
from illustrations import ASSETS

RISE = 270.0
STACK = 12.0
MARGIN = 50.0
TARGET_GRADE = 2.0
DOUBLE_EDGE_MARGIN = 40.0
STOCK_HEIGHT = 70.0
PALE = "#f8f5ec"
PANEL = "#fffdf6"
INK = "#20342f"
MUTED = "#42564d"
LINE = "#d8dfd1"
DECK = "#e1e9d9"
ROUTE = "#11665c"
UPPER = "#a64b2e"


@dataclass(frozen=True)
class Option:
    name: str
    colour: str
    radius: float
    turns: float
    tangent: float = 0.0

    @property
    def pitch(self) -> float:
        return RISE / self.turns

    @property
    def run(self) -> float:
        return self.turns * (2 * pi * self.radius + 2 * self.tangent)

    @property
    def grade(self) -> float:
        return 100 * RISE / self.run

    @property
    def diameter(self) -> float:
        return 2 * (self.radius + MARGIN)

    @property
    def footprint(self) -> str:
        if self.tangent:
            return f"{self.diameter + self.tangent:,.0f} × {self.diameter:,.0f} mm"
        return f"Ø {self.diameter:,.0f} mm"


def label(
    x: float, y: float, text: str, style: str, *, anchor: str = "start", colour: str = INK
) -> str:
    return (
        f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" class="{style}" '
        f'fill="{colour}">{escape(text)}</text>'
    )


def path(d: str, colour: str, width: float, *, dash: str = "") -> str:
    dashed = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" '
        f'stroke-linecap="round" stroke-linejoin="round"{dashed}/>'
    )


def dot(x: float, y: float, radius: float, colour: str) -> str:
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{colour}"/>'


def panel(width: int, height: int) -> str:
    return f'<rect width="{width}" height="{height}" rx="16" fill="{PANEL}" stroke="{LINE}"/>'


def group(x: int, y: int, content: list[str]) -> str:
    return f'<g transform="translate({x} {y})">' + "".join(content) + "</g>"


def stadium(cx: float, cy: float, radius: float, half_tangent: float) -> str:
    left, right = cx - half_tangent, cx + half_tangent
    top, bottom = cy - radius, cy + radius
    return (
        f"M {left:.2f} {top:.2f} H {right:.2f} A {radius:.2f} {radius:.2f} 0 0 1 "
        f"{right:.2f} {bottom:.2f} H {left:.2f} A {radius:.2f} {radius:.2f} 0 0 1 "
        f"{left:.2f} {top:.2f} Z"
    )


def option_card(x: int, option: Option) -> str:
    cx, cy, scale = 148, 172, 0.100
    radius = option.radius * scale
    margin = MARGIN * scale
    half_tangent = option.tangent * scale / 2
    outline = stadium(cx, cy, radius + margin, half_tangent)
    opening = stadium(cx, cy, radius - margin, half_tangent)
    centreline = stadium(cx, cy, radius, half_tangent)
    left = cx - radius - half_tangent
    right = cx + radius + half_tangent
    note = f"{option.turns:g} turns · {option.run / 1000:.2f} m core run"
    shapes = [
        panel(296, 378),
        label(22, 32, option.name, "heading"),
        label(22, 56, note, "note", colour=MUTED),
        f'<path d="{outline} {opening}" fill="{DECK}" fill-rule="evenodd"/>',
        path(outline, "#aabaaa", 0.9),
        path(opening, "#aabaaa", 0.9),
        path(centreline, ROUTE, 2.2),
        dot(left, cy, 4.6, ROUTE),
    ]
    if option.turns % 1:
        shapes.extend((dot(right, cy, 4.6, UPPER), label(left + 11, cy + 4, "L", "small")))
        shapes.append(label(right - 11, cy + 4, "U", "small", anchor="end", colour=UPPER))
    else:
        shapes.extend(
            (
                dot(left, cy, 6.3, UPPER),
                dot(left, cy, 3.4, ROUTE),
                label(left + 11, cy + 4, "L/U", "small"),
            )
        )
    if option.tangent:
        shapes.append(
            label(
                cx,
                260,
                f"Two {option.tangent:.0f} mm straights",
                "small",
                anchor="middle",
                colour=MUTED,
            )
        )
    shapes.extend(
        (
            label(cx, 291, option.footprint, "dimension", anchor="middle"),
            path("M 22 305 H 274", LINE, 1),
            label(22, 352, f"{option.grade:.2f}%", "grade", colour=option.colour),
            label(274, 331, f"{option.pitch:.0f} mm pitch", "note", anchor="end"),
            label(274, 354, f"{option.pitch - STACK:.0f} mm clear", "note", anchor="end"),
        )
    )
    return group(x, 118, shapes)


def rise_chart(options: tuple[Option, ...]) -> str:
    left, right, top, bottom = 76, 667, 101, 222
    shapes = [
        panel(708, 290),
        label(25, 38, "Developed rise", "heading"),
        label(25, 62, "Railhead climb against horizontal core run", "note", colour=MUTED),
        label(33, 85, "mm", "small", colour=MUTED),
    ]
    for height in (0, 90, 180, 270):
        y = bottom - (bottom - top) * height / RISE
        shapes.extend(
            (
                path(f"M {left} {y} H {right}", LINE, 1),
                label(left - 9, y + 4, str(height), "small", anchor="end", colour=MUTED),
            )
        )
    for run_m in (0, 5, 10, 15):
        x = left + (right - left) * run_m / 15
        shapes.extend(
            (
                path(f"M {x} {top} V {bottom}", LINE, 1),
                label(x, bottom + 21, f"{run_m} m", "small", anchor="middle", colour=MUTED),
            )
        )
    for number, option in enumerate(options):
        end = left + (right - left) * option.run / 15000
        shapes.extend(
            (
                path(f"M {left} {bottom} L {end:.2f} {top}", option.colour, 2.3),
                dot(end, top, 4, option.colour),
                path(f"M {30 + number * 167} 266 h 17", option.colour, 2.8),
                label(54 + number * 167, 271, option.name, "small"),
            )
        )
    return group(44, 553, shapes)


def clearance_section(y: int, stock_height: float = 0) -> str:
    envelope: list[str] = []
    if stock_height:
        stock_top = 190 - stock_height
        envelope = [
            f'<rect x="205" y="{stock_top}" width="80" height="{stock_height}" rx="3" '
            f'fill="{DECK}" stroke="{ROUTE}"/>',
            label(245, 157, f"{stock_height:.0f} mm", "small", anchor="middle"),
            label(245, 175, "stock", "small", anchor="middle"),
        ]
    return group(
        768,
        y,
        [
            panel(508, 290),
            label(25, 38, "Clearance between laps", "heading"),
            label(25, 62, "Section through the 90 mm pitch options", "note", colour=MUTED),
            '<rect x="142" y="100" width="205" height="12" fill="#b8c6ad"/>',
            '<rect x="142" y="190" width="205" height="12" fill="#b8c6ad"/>',
            *envelope,
            path("M 142 100 H 347 M 142 190 H 347", ROUTE, 2),
            path("M 135 100 H 121 V 190 H 135", INK, 1.2),
            path("M 354 112 H 368 V 190 H 354", INK, 1.2),
            label(112, 143, "90 mm", "dimension", anchor="end"),
            label(112, 162, "pitch", "small", anchor="end", colour=MUTED),
            label(380, 148, "78 mm", "dimension"),
            label(380, 167, "clear", "small", colour=MUTED),
            path("M 211 108 L 226 84 H 269", MUTED, 1),
            label(277, 88, "12 mm stack", "small", colour=MUTED),
            label(25, 229, "Railhead to underside of the upper deck.", "note", colour=MUTED),
            label(
                25,
                251,
                "Check the lowest bracket and the tallest moving stock.",
                "small",
                colour=MUTED,
            ),
            label(
                25,
                272,
                "Check the minimum gap where the approaches overlap.",
                "small",
                colour=MUTED,
            ),
        ],
    )


def document(title: str, description: str, height: int, content: list[str]) -> str:
    return "\n".join(
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="{height}" '
            f'viewBox="0 0 1320 {height}" role="img" aria-labelledby="title description">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="description">{escape(description)}</desc>',
            """<style>
text {font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif}
.title {font-size: 42px; font-weight: 700; letter-spacing: -0.8px}
.subtitle {font-size: 18px; font-weight: 500}
.heading {font-size: 22px; font-weight: 700}
.dimension {font-size: 19px; font-weight: 700}
.note {font-size: 16px; font-weight: 500}
.small {font-size: 14px; font-weight: 500}
.grade {font-size: 34px; font-weight: 700; letter-spacing: -0.5px}
</style>""",
            f'<rect width="1320" height="{height}" fill="{PALE}"/>',
            label(44, 56, title, "title"),
            label(
                46,
                87,
                f"{RISE:.0f} mm railhead rise · {TARGET_GRADE:.2f}% design target · 00-BF planning example",
                "subtitle",
                colour=MUTED,
            ),
            *content,
            "</svg>",
            "",
        )
    )


def single_track_svg(options: tuple[Option, ...]) -> str:
    content = [
        *(option_card(44 + 312 * index, option) for index, option in enumerate(options)),
        path("M 46 523 H 78", ROUTE, 2.2),
        label(88, 527, "Track centre-line", "small", colour=MUTED),
        '<rect x="244" y="517" width="32" height="11" rx="2" fill="#e1e9d9" stroke="#aabaaa"/>',
        label(286, 527, "50 mm deck margin each side", "small", colour=MUTED),
        dot(549, 522, 4.2, ROUTE),
        label(560, 527, "L lower mouth", "small", colour=MUTED),
        dot(694, 522, 4.2, UPPER),
        label(705, 527, "U upper mouth", "small", colour=MUTED),
        path("M 862 522 h 100 m -100 -4 v 8 m 100 -8 v 8", INK, 1.3),
        label(973, 527, "1 m", "small", colour=MUTED),
        label(1274, 527, "Plan views share one scale", "small", anchor="end", colour=MUTED),
        rise_chart(options),
        clearance_section(553),
        group(
            44,
            864,
            [
                panel(1232, 78),
                label(23, 30, "Allow room at both mouths", "note"),
                label(
                    23,
                    55,
                    "Footprints cover the core and deck. Add level leads, easements and access.",
                    "small",
                    colour=MUTED,
                ),
                path("M 603 19 V 60", LINE, 1),
                label(627, 30, "Reserve the full single-track helix", "note"),
                label(
                    627,
                    55,
                    "Hold the opposing train on level track until the last vehicle clears.",
                    "small",
                    colour=MUTED,
                ),
            ],
        ),
    ]
    return document(
        "Single-track helix comparison",
        "Four 00-BF helix plans to one scale for a 270 mm railhead climb. R600 circle is 2.39%, "
        "R750 circle 1.91%, R950 circle 1.81% and R600 oval 2.00%. Includes developed slopes, "
        "deck clearances and operating rules.",
        966,
        content,
    )


def two_track_svg(inner: Option, outer: Option) -> str:
    spacing = outer.radius - inner.radius
    edge = DOUBLE_EDGE_MARGIN
    outer_diameter = 2 * (outer.radius + edge)
    ring = 2 * edge + spacing
    centre_x, centre_y, scale = 186, 170, 0.108
    outer_edge = stadium(centre_x, centre_y, (outer.radius + edge) * scale, 0)
    inner_edge = stadium(centre_x, centre_y, (inner.radius - edge) * scale, 0)
    plan = [
        panel(708, 290),
        label(25, 38, "Plan envelope", "heading"),
        label(25, 62, f"Two concentric tracks · {spacing:.0f} mm centres", "note", colour=MUTED),
        f'<path d="{outer_edge} {inner_edge}" fill="{DECK}" fill-rule="evenodd"/>',
        path(outer_edge, "#aabaaa", 1),
        path(inner_edge, "#aabaaa", 1),
        label(centre_x, 282, f"Ø {outer_diameter:,.0f} mm", "dimension", anchor="middle"),
        label(382, 216, f"{edge:.0f} mm margin at each deck edge", "note"),
        label(382, 245, f"{ring:.0f} mm deck ring", "note"),
    ]
    grades = [
        panel(708, 245),
        label(25, 38, "Gradient by road", "heading"),
        label(
            25, 62, f"{inner.turns:g} full turns · {inner.pitch:.0f} mm pitch", "note", colour=MUTED
        ),
    ]
    chart_start, grade_scale = 165, 210
    target_x = chart_start + TARGET_GRADE * grade_scale
    grades.extend(
        (
            path(f"M {target_x} 87 V 188", MUTED, 1.2, dash="4 5"),
            label(
                target_x, 82, f"{TARGET_GRADE:.2f}% target", "small", anchor="middle", colour=MUTED
            ),
        )
    )
    for index, option in enumerate((inner, outer)):
        rail = stadium(centre_x, centre_y, option.radius * scale, 0)
        legend_y = 108 + 50 * index
        plan.extend(
            (
                path(rail, option.colour, 2.8),
                path(f"M 382 {legend_y} h 29", option.colour, 2.8),
                label(423, legend_y + 5, f"{option.name} · R{option.radius:.0f}", "dimension"),
            )
        )
        grade_y = 110 + index * 53
        grades.extend(
            (
                label(25, grade_y + 5, f"R{option.radius:.0f}", "dimension"),
                path(
                    f"M {chart_start} {grade_y} h {option.grade * grade_scale:.2f}",
                    option.colour,
                    8,
                ),
                label(
                    685,
                    grade_y + 5,
                    f"{option.grade:.2f}%",
                    "dimension",
                    anchor="end",
                    colour=option.colour,
                ),
                label(
                    chart_start,
                    grade_y + 22,
                    f"{option.run / 1000:.2f} m horizontal core run",
                    "small",
                    colour=MUTED,
                ),
            )
        )
    grades.append(
        label(25, 220, "The shorter inner road sets the steeper grade.", "note", colour=MUTED)
    )

    body_gap = passing_gap(inner.radius, spacing)
    content = [
        group(44, 118, plan),
        clearance_section(118, STOCK_HEIGHT),
        group(44, 429, grades),
        group(
            768,
            429,
            [
                panel(508, 245),
                label(25, 38, "Operating both roads", "heading"),
                label(
                    25, 67, "Reserve each road through its approach and exit.", "note", colour=MUTED
                ),
                label(
                    25,
                    94,
                    "Use the outer road for ascent where the layout permits.",
                    "small",
                    colour=MUTED,
                ),
                label(25, 132, f"{body_gap:.1f} mm nominal passing gap", "dimension"),
                label(25, 157, "260 × 37 mm bodies · 186 mm between pivots", "small", colour=MUTED),
                label(
                    25,
                    200,
                    "Allow room for level holds and vertical easements.",
                    "small",
                    colour=MUTED,
                ),
                label(
                    25, 219, "Include recovery access beyond this footprint.", "small", colour=MUTED
                ),
            ],
        ),
    ]
    return document(
        "Two-track helix",
        "A 270 mm 00-BF climb using concentric R750 and R810 tracks. The 60 mm centres give "
        "passing clearance for the reference stock. The 90 mm pitch and 12 mm deck stack give "
        "78 mm clear height. The core deck footprint is 1700 mm diameter.",
        698,
        content,
    )


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify both committed drawings")
    args = parser.parse_args()
    radius = 600.0
    turns = 3.0
    oval_tangent = (RISE / turns / (TARGET_GRADE / 100) - 2 * pi * radius) / 2
    options = (
        Option("R600 circle", "#a64b2e", radius, turns),
        Option("R750 circle", "#11665c", 750, 3),
        Option("R950 circle", "#365a80", 950, 2.5),
        Option("R600 oval", "#715829", radius, turns, oval_tangent),
    )
    if not isclose(options[-1].grade, TARGET_GRADE, abs_tol=1e-10):
        raise ValueError("Oval tangents do not meet the design grade")
    drawings = {
        "single-track-helix.svg": single_track_svg(options),
        "two-track-helix.svg": two_track_svg(
            Option("Inner", ROUTE, 750, 3), Option("Outer", UPPER, 810, 3)
        ),
    }
    for name, svg in drawings.items():
        target = ASSETS / name
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != svg:
                raise SystemExit(f"Regenerate {name} with playbook/helix_comparison.py")
        else:
            target.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
