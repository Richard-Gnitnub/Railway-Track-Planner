"""Draw the dimensioned PB-002 ladder from measured turnout centre-lines.

Run from the repository root with .venv/bin/python playbook/futers_worked.py.
Coordinates are model millimetres, with +x along the shelf and +y across it.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from math import atan, atan2, cos, isclose, radians, sin

from illustrations import ASSETS, COPPER, INK, LINE, MUTED, TEAL, dot, label, panel, rail, write

from railway_track_planner.geometry import Arc, Line, Point, Pose

SHELF_LENGTH = 2150
SHELF_WIDTH = 250
STAGING_LENGTH = 520
STOP_POSITION = 2130
FIRST_TOE = Point(70, 50)
TRACK_CENTRES = 50
STRAIGHT_GAP = 45
MIN_RADIUS = 500
REQUIRED_BERTH = 480 + 20


@dataclass(frozen=True)
class Template:
    number: int
    minimum_radius: float
    branch: tuple[Point, ...]


@dataclass(frozen=True)
class Turnout:
    template: Template
    toe: Point
    tangent: Line
    return_curve: Arc

    @property
    def parallel(self) -> Pose:
        return self.return_curve.end


def fit_ladder(templates: tuple[Template, ...], return_radius: float) -> tuple[Turnout, ...]:
    ladder = []
    toe = FIRST_TOE
    for template in templates:
        angle = atan(1 / template.number)
        prior, exit_point = template.branch[-2:]
        sample_heading = atan2(exit_point.y - prior.y, exit_point.x - prior.x)
        if not isclose(exit_point.x, 300, abs_tol=0.01):
            raise ValueError(f"B{template.number} missed the 300 mm branch datum")
        if not isclose(sample_heading, angle, abs_tol=radians(0.25)):
            raise ValueError(f"B{template.number} branch samples disagree with the exit tangent")
        exit_pose = Pose(Point(toe.x + exit_point.x, toe.y + exit_point.y), angle)
        remaining_offset = TRACK_CENTRES - exit_point.y - return_radius * (1 - cos(angle))
        tangent_length = remaining_offset / sin(angle)
        if tangent_length <= 0:
            raise ValueError(f"B{template.number} leaves no tangent before the return curve")
        tangent = Line(exit_pose, tangent_length)
        curve = Arc(tangent.end, return_radius * angle, -1 / return_radius)
        turnout = Turnout(template, toe, tangent, curve)
        if not isclose(turnout.parallel.y, toe.y + TRACK_CENTRES, abs_tol=1e-8):
            raise ValueError("Return curve missed the parallel road")
        if not isclose(turnout.parallel.heading, 0, abs_tol=1e-8):
            raise ValueError("Return curve missed the parallel road heading")
        ladder.append(turnout)
        toe = Point(turnout.parallel.x + STRAIGHT_GAP, turnout.parallel.y)
    return tuple(ladder)


def controlling_radius(ladder: tuple[Turnout, ...]) -> float:
    return min(
        min(turnout.template.minimum_radius, abs(1 / turnout.return_curve.signed_curvature))
        for turnout in ladder
    )


def draw_plan(ladder: tuple[Turnout, ...], top: int, title: str, caption: str, colour: str) -> str:
    scale = 0.455
    left = 258
    board_top = top + 74

    def x(value: float) -> float:
        return left + value * scale

    def y(value: float) -> float:
        return board_top + (SHELF_WIDTH - value) * scale

    def straight(from_x: float, to_x: float, track_y: float, ink: str = INK) -> str:
        return rail(f"M {x(from_x):.2f} {y(track_y):.2f} H {x(to_x):.2f}", ink, 2.7)

    board_right = x(SHELF_LENGTH)
    bottom = y(0)
    stage_x = x(-STAGING_LENGTH)
    shortest_start = ladder[-1].parallel.x
    parts = [
        panel(16, top, 1286, 249),
        label(37, top + 35, title, "heading"),
        label(37, top + 60, caption, "note"),
        f'<rect x="{left}" y="{board_top}" width="{board_right - left:.2f}" '
        f'height="{SHELF_WIDTH * scale:.2f}" fill="#eef3e9" stroke="#7a8c7e"/>',
    ]
    for tick in range(100, SHELF_LENGTH, 100):
        xx = x(tick)
        parts.append(rail(f"M {xx:.2f} {board_top} V {bottom:.2f}", LINE, 0.7))
    for tick in range(25, SHELF_WIDTH, 25):
        yy = y(tick)
        parts.append(rail(f"M {left} {yy:.2f} H {board_right:.2f}", LINE, 0.7))
    parts.extend(
        (
            rail(f"M {stage_x:.2f} {y(FIRST_TOE.y):.2f} H {left}", MUTED, 2.7, dash="7 5"),
            label(44, round(y(FIRST_TOE.y)) - 12, "C · 520 mm staging lead", "note"),
            rail(f"M {left} {board_top} V {bottom:.2f}", MUTED, 1.3, dash="4 4"),
            label(left, round(bottom) + 17, "0", "small", "middle"),
        )
    )
    for station in (500, 1000, 1500, 2000):
        parts.append(
            label(round(x(station)), round(bottom) + 17, f"{station:,}", "small", "middle")
        )
    parts.append(label(round(board_right), round(bottom) + 17, "2,150 mm", "small", "middle"))

    entry = 0.0
    for index, turnout in enumerate(ladder):
        toe_y = turnout.toe.y
        parts.append(straight(entry, STOP_POSITION, toe_y))
        points = [
            (x(turnout.toe.x + point.x), y(toe_y + point.y)) for point in turnout.template.branch
        ]
        branch = "M " + " L ".join(f"{xx:.2f} {yy:.2f}" for xx, yy in points)
        normal_end = turnout.parallel
        tangent_end = turnout.tangent.end
        radius = abs(scale / turnout.return_curve.signed_curvature)
        branch += (
            f" L {x(tangent_end.x):.2f} {y(tangent_end.y):.2f}"
            f" A {radius:.2f} {radius:.2f} 0 0 1 {x(normal_end.x):.2f} {y(normal_end.y):.2f}"
        )
        parts.extend(
            (
                rail(branch, INK, 2.7),
                dot(round(x(turnout.toe.x)), round(y(toe_y)), TEAL, 4),
                label(
                    round(x(turnout.toe.x)) + 6,
                    round(y(toe_y)) + 17,
                    f"T{index + 1} · B{turnout.template.number}",
                    "small",
                ),
                label(1250, round(y(toe_y)) + 4, ("A", "B", "S1")[index], "note"),
            )
        )
        entry = normal_end.x
    parts.extend(
        (
            straight(shortest_start, STOP_POSITION, ladder[-1].parallel.y, colour),
            label(1250, round(y(ladder[-1].parallel.y)) + 4, "S2", "note"),
        )
    )
    standing_starts = [turnout.parallel.x for turnout in ladder] + [shortest_start]
    track_positions = [turnout.toe.y for turnout in ladder] + [ladder[-1].parallel.y]
    for track_y, standing_start in zip(track_positions, standing_starts, strict=True):
        stop = x(STOP_POSITION)
        yy = y(track_y)
        parts.append(rail(f"M {stop:.2f} {yy - 4:.2f} v 8", INK, 1.5))
        parts.append(rail(f"M {x(standing_start):.2f} {yy - 4:.2f} v 8", MUTED, 1.5))
    mark = y(ladder[-1].parallel.y)
    start, end = x(shortest_start), x(STOP_POSITION)
    dim_y = mark - 12
    parts.extend(
        (
            rail(
                f"M {start:.2f} {mark + 4:.2f} V {dim_y:.2f} H {end:.2f} V {mark - 4:.2f}",
                colour,
                1.5,
            ),
            label(
                round((start + end) / 2),
                round(dim_y) - 5,
                f"{STOP_POSITION - shortest_start:.1f} mm",
                "small",
                "middle",
            ),
        )
    )
    return "".join(parts)


def main() -> None:
    data = json.loads((ASSETS / "futers-b-turnouts.json").read_text(encoding="utf-8"))
    templates = {
        entry["number"]: Template(
            entry["number"],
            entry["minimum_radius_mm"],
            tuple(Point(*point) for point in entry["branch_xy_mm"]),
        )
        for entry in data["turnouts"]
    }
    mixed_templates = tuple(templates[number] for number in (6, 7, 8))
    mixed = fit_ladder(mixed_templates, 600)
    all_b8 = fit_ladder((templates[8],) * 3, 600)
    tight = fit_ladder(mixed_templates, 450)
    if (
        controlling_radius(mixed) < MIN_RADIUS
        or STOP_POSITION - mixed[-1].parallel.x < REQUIRED_BERTH
    ):
        raise ValueError("Mixed ladder failed the worked acceptance limits")
    if (
        controlling_radius(all_b8) < MIN_RADIUS
        or STOP_POSITION - all_b8[-1].parallel.x >= REQUIRED_BERTH
    ):
        raise ValueError("All-B8 ladder must pass radius and fail the berth length")
    if (
        controlling_radius(tight) >= MIN_RADIUS
        or STOP_POSITION - tight[-1].parallel.x < REQUIRED_BERTH
    ):
        raise ValueError("Tight return must fail radius and pass the berth length")

    body = draw_plan(mixed, 111, "B6, B7, B8", "600 mm returns · radius and berth pass", TEAL)
    body += draw_plan(
        all_b8, 376, "B8 at every toe", "600 mm returns · radius passes, berth fails", COPPER
    )
    body += label(
        37,
        655,
        "Board outlines share one scale. Ticks mark standing limits. Bars measure the last road.",
        "note",
    )
    write(
        "futers-worked-ladder.svg",
        1320,
        676,
        "Three turnouts on a 2,150 mm shelf",
        "00-BF · 50 mm track centres · 500 mm minimum radius · 500 mm required standing length",
        body,
    )
    for name, ladder in (("mixed", mixed), ("all B8", all_b8), ("450 mm return", tight)):
        print(
            f"{name}: R{controlling_radius(ladder):.1f}, shortest berth {STOP_POSITION - ladder[-1].parallel.x:.1f}, "
            f"toes {[round(t.toe.x, 1) for t in ladder]}, parallel ends {[round(t.parallel.x, 1) for t in ladder]}"
        )


if __name__ == "__main__":
    main()
