"""Generate two original curved PB-002 worked plans in model millimetres."""

from __future__ import annotations

import json
from itertools import pairwise
from math import atan, ceil, cos, isclose, pi, sin, tan

from futers_curve_geometry import (
    Plan,
    Road,
    Run,
    Stage,
    Strip,
    Switch,
    branch,
    horizontal,
)
from futers_haymarket import haymarket
from futers_worked import Template
from illustrations import ASSETS, INK, MUTED, TEAL, dot, label, rail, write

from railway_track_planner.geometry import Arc, Line, Point, Pose


def victoria_park(templates: dict[int, Template]) -> Plan:
    """Single staging road, two passenger faces, parcels and a pilot pocket."""
    b6, b8 = templates[6], templates[8]
    y_parcels, y_short, y_long = 60, 122, 184
    first = Point(95, y_parcels)
    short_toe = Point(510, y_parcels)
    theta = atan(1 / b6.number)
    exit_point = b6.branch[-1]
    if y_long - y_parcels <= 2 * exit_point.y:
        raise ValueError("Victoria Park has no room between the B6 exit datums")
    # Two equal regular vees face opposite ways with their exit tangents on one line.
    intercept = exit_point.x - exit_point.y / tan(theta)
    long_toe = Point(first.x + 2 * intercept + (y_long - y_parcels) / tan(theta), y_long)
    first_branch = branch(b6, Pose(first, 0))
    long_branch = branch(b6, Pose(long_toe, pi))
    crossover = Run((first_branch.points[-1], long_branch.points[-1]))
    diagonal_start, diagonal_end = crossover.points
    if not isclose(
        (diagonal_end.y - diagonal_start.y) / (diagonal_end.x - diagonal_start.x),
        tan(theta),
        abs_tol=1e-8,
    ):
        raise ValueError("Victoria Park crossover exit tangents failed to meet")

    short_branch = branch(b8, Pose(short_toe, 0))
    phi = atan(1 / b8.number)
    radius = 680
    short_exit = short_branch.points[-1]
    offset = y_short - short_exit.y - radius * (1 - cos(phi))
    tangent = Line(Pose(short_exit, phi), offset / sin(phi))
    curve = Arc(tangent.end, radius * phi, -1 / radius)
    if not isclose(curve.end.y, y_short, abs_tol=1e-8) or not isclose(
        curve.end.heading, 0, abs_tol=1e-8
    ):
        raise ValueError("Victoria Park return missed the two-car platform alignment")

    stop_long, stop_short, stop_parcels, stop_pocket = 1795, 1585, 1670, 480
    clear_long, clear_short, clear_pocket = long_toe.x + 60, curve.end.x, 600
    clear_parcels = clear_short
    return Plan(
        "Victoria Park",
        "Single approach, two passenger faces, parcels and a pilot pocket",
        1850,
        275,
        2850,
        y_long,
        (
            horizontal(0, stop_parcels, y_parcels),
            first_branch,
            crossover,
            long_branch,
            horizontal(stop_pocket, stop_long, y_long),
            short_branch,
            Run((tangent.start.point, tangent.end.point)),
            Run(curve.sample(6), radius),
            horizontal(curve.end.x, stop_short, y_short),
        ),
        (
            Switch("T1", 6, first),
            Switch("T2", 8, short_toe),
            Switch("T3", 6, long_toe),
        ),
        (
            Road("Parcels", y_parcels, clear_parcels, stop_parcels, 220),
            Road("P2 · 2 cars", y_short, clear_short, stop_short, 340),
            Road("P3 · 3 cars", y_long, clear_long, stop_long, 500),
            Road("H · pilot pocket", y_long, clear_pocket, stop_pocket, 110),
        ),
        (Stage("C · staging", y_parcels, 520),),
        (
            Strip("", clear_parcels + 10, stop_parcels, 21, 37),
            Strip("", clear_short + 10, stop_short, 83, 99),
            Strip("", clear_long + 10, stop_long, 211, 247),
        ),
    )


def render(plan: Plan, filename: str) -> None:
    plan.verify()
    scale = 0.475
    _, board_depth = plan.board_extents()
    stage_geometry = [(stage, *plan.stage_endpoints(stage)) for stage in plan.stages]
    shelf_width, _ = plan.board_extents()
    left = min(-shelf_width / 2, *(first.x for _, first, _ in stage_geometry))
    top = max(board_depth, *(first.y for _, first, _ in stage_geometry))

    def xy(world: Point) -> tuple[float, float]:
        return 46 + (world.x - left) * scale, 143 + (top - world.y) * scale

    def path(points: tuple[Point, ...], action: str = "M", world: bool = False) -> str:
        drawn: list[Point] = []
        for first, last in pairwise(points):
            count = max(1, ceil(first.distance_to(last) / 12))
            drawn.extend(
                Point(
                    first.x + (last.x - first.x) * factor / count,
                    first.y + (last.y - first.y) * factor / count,
                )
                for factor in range(count)
            )
        drawn.append(points[-1])
        positions = [xy(point if world else plan.project(point)) for point in drawn]
        return action + " " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in positions)

    def band(x0: float, x1: float, y0: float, y1: float) -> str:
        return (
            path((Point(x0, y0), Point(x1, y0), Point(x1, y1), Point(x0, y1), Point(x0, y0))) + " Z"
        )

    def anchor(point: Point) -> tuple[int, int]:
        return tuple(round(value) for value in xy(plan.project(point)))

    def tick(station: float, lateral: float, colour: str, size: float = 6) -> str:
        return rail(
            path((Point(station, lateral - size), Point(station, lateral + size))), colour, 1.35
        )

    pieces = [
        f'<path d="{band(0, plan.length, 0, plan.depth)}" fill="#e5e9d9" '
        'stroke="#88917e" stroke-width="1.2"/>',
    ]
    for y in range(25, int(plan.depth), 25):
        pieces.append(rail(path((Point(0, y), Point(plan.length, y))), "#d5ddcd", 0.55))
    for station in range(100, int(plan.length), 100):
        pieces.append(rail(path((Point(station, 0), Point(station, plan.depth))), "#d5ddcd", 0.55))
    for strip in plan.strips:
        pieces.append(
            f'<path d="{band(strip.x0, strip.x1, strip.y0, strip.y1)}" '
            'fill="#cbb28e" stroke="#8f7859" stroke-width="0.9"/>'
        )
        if strip.name:
            x, y = anchor(Point((strip.x0 + strip.x1) / 2, (strip.y0 + strip.y1) / 2))
            pieces.append(label(x, y + 4, strip.name, "small", "middle"))
    shapes = [path(run.points) for run in plan.runs]
    pieces.extend(rail(shape, "#a8ad9a", 6) for shape in shapes)
    pieces.extend(rail(shape, INK, 2.15) for shape in shapes)
    for index, (stage, first, last) in enumerate(stage_geometry):
        pieces.append(rail(path((first, last), world=True), MUTED, 2.1, dash="6 5"))
        x, y = xy(first)
        pieces.append(
            label(
                round(x) + 2,
                round(y) + (-10 if index == 0 else 41),
                f"{stage.name} · {stage.length:.0f} mm",
                "note",
            )
        )
    for turnout in plan.switches:
        x, y = anchor(turnout.at)
        pieces.extend(
            (
                dot(x, y, TEAL, 4),
                f'<rect x="{x - 25}" y="{y - 27}" width="53" height="19" rx="5" fill="#fffdf6"/>',
                label(x + 1, y - 13, f"{turnout.id} · B{turnout.number}", "small", "middle"),
            )
        )
    for road in plan.roads:
        pieces.extend((tick(road.start, road.y, TEAL), tick(road.stop, road.y, INK)))
        x, y = anchor(Point(road.stop, road.y))
        if road.stop > road.start:
            pieces.append(label(x + 12, y + 4, road.name, "note"))
        else:
            pieces.append(label(x - 11, y - 9, road.name, "note", "end"))

    baseline = round(143 + top * scale + 53)
    pieces.extend(
        (
            rail(f"M 46 {baseline} h 95 m -95 -4 v 8 m 95 -8 v 8", INK, 1.4),
            label(151, baseline + 5, "200 mm", "small"),
            label(
                270,
                baseline + 5,
                f"Scene envelope {shelf_width:,.0f} × {board_depth:.0f} mm · overall depth {plan.overall_depth():.0f} mm",
                "note",
            ),
            label(
                46,
                baseline + 34,
                "Green marks are provisional standing limits. Platform outlines show position only.",
                "note",
            ),
        )
    )
    write(
        filename,
        1320,
        baseline + 59,
        plan.name,
        f"{plan.subtitle} · 00-BF · R{plan.scenic_radius:,.0f} datum",
        "".join(pieces),
    )


def main() -> None:
    data = json.loads((ASSETS / "futers-b-turnouts.json").read_text(encoding="utf-8"))
    templates = {
        row["number"]: Template(
            row["number"],
            row["minimum_radius_mm"],
            tuple(Point(*point) for point in row["branch_xy_mm"]),
        )
        for row in data["turnouts"]
    }
    for plan, filename in (
        (victoria_park(templates), "futers-victoria-park.svg"),
        (haymarket(templates), "futers-newcastle-haymarket.svg"),
    ):
        render(plan, filename)
        width, depth = plan.board_extents()
        print(
            f"{plan.name}: scene {width:.1f} × {depth:.1f} mm, "
            f"overall depth {plan.overall_depth():.1f} mm, "
            f"minimum radius ≥{plan.minimum_radius_bound():.1f} mm"
        )
        for road in plan.roads:
            print(f"  {road.name}: {plan.standing_length(road):.1f} mm, requires {road.required:g}")


if __name__ == "__main__":
    main()
