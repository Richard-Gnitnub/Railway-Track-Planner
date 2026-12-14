"""Generate the curved Gallowgate planning example and verify its release geometry."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from itertools import pairwise
from math import atan, ceil, cos, isclose, radians, sin

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, branch, horizontal
from futers_worked import Template
from illustrations import ASSETS, COPPER, INK, MUTED, TEAL, dot, label, panel, rail, write

from railway_track_planner.geometry import Arc, Line, Point, Pose

PLATFORM_Y = 58.0
BYPASS_Y = 134.0
PARCELS_Y = 200.0
POCKET_Y = 260.0
LOCO_LENGTH = 90.0
STOPPING_ALLOWANCE = 20.0
RELEASE_REQUIRED = LOCO_LENGTH + STOPPING_ALLOWANCE
PLATE_LENGTH = 150.0
PLATE_HALF_WIDTH = 17.0
END_SETBACK = 8.0
MODULE_HALF_DEPTH = 65.0
ALIGNMENT_ANGLE = radians(8.0)
APPROACH_RADIUS = 900.0
RETURN_RADIUS = 720.0
ScreenProjection = Callable[[Point], tuple[float, float]]


@dataclass(frozen=True)
class ReleaseRoad:
    name: str
    approach: Arc
    tangent: Line
    deck: Line


def connect_parallel(template: Template, toe: Point, target_y: float) -> tuple[Run, ...]:
    """Match the template crossing tangent to a horizontal developed road."""
    crossing = branch(template, Pose(toe, 0))
    angle = atan(1 / template.number)
    exit_point = crossing.points[-1]
    offset = target_y - exit_point.y - RETURN_RADIUS * (1 - cos(angle))
    tangent = Line(Pose(exit_point, angle), offset / sin(angle))
    return_arc = Arc(tangent.end, RETURN_RADIUS * angle, -1 / RETURN_RADIUS)
    if not isclose(return_arc.end.y, target_y) or not isclose(
        return_arc.end.heading, 0, abs_tol=1e-9
    ):
        raise ValueError("Return arc does not meet its receiving road")
    return crossing, Run(tangent.sample()), Run(return_arc.sample(), RETURN_RADIUS)


def station_plan(templates: dict[int, Template]) -> Plan:
    end = 2500.0
    first = Point(160.0, PLATFORM_Y)
    second = Point(835.0, BYPASS_Y)
    third = Point(1580.0, PARCELS_Y)
    bypass = connect_parallel(templates[6], first, BYPASS_Y)
    parcels = connect_parallel(templates[7], second, PARCELS_Y)
    pocket = connect_parallel(templates[8], third, POCKET_Y)
    bypass_start = bypass[-1].points[-1].x
    parcels_start = parcels[-1].points[-1].x
    pocket_start = pocket[-1].points[-1].x
    if not (bypass_start < second.x and parcels_start < third.x < pocket_start):
        raise ValueError("Turnout toes fall inside the preceding connection")
    return Plan(
        "Gallowgate",
        "Three turnouts and a hidden sector plate",
        end,
        305.0,
        4100.0,
        POCKET_Y,
        (
            horizontal(0, end, PLATFORM_Y),
            *bypass,
            horizontal(bypass_start, end, BYPASS_Y),
            *parcels,
            horizontal(parcels_start, 2435.0, PARCELS_Y),
            *pocket,
            horizontal(pocket_start, 2370.0, POCKET_Y),
        ),
        (Switch("T1", 6, first), Switch("T2", 7, second), Switch("T3", 8, third)),
        (
            Road("Platform P", PLATFORM_Y, 1500.0, 2390.0, 500.0),
            Road("Bypass R", BYPASS_Y, parcels_start + 8, end, RELEASE_REQUIRED),
            Road("Parcels G", PARCELS_Y, pocket_start, 2435.0, 195.0),
            Road("Shunter pocket H", POCKET_Y, pocket_start, 2370.0, RELEASE_REQUIRED),
            Road(
                "Parcels reversing lead",
                PARCELS_Y,
                parcels_start + 8,
                third.x - 8,
                RELEASE_REQUIRED,
            ),
        ),
        (Stage("C", PLATFORM_Y, 520.0),),
        (Strip("", 1490.0, 2420.0, 17.0, 37.0),),
    )


def release_road(name: str, start_y: float) -> ReleaseRoad:
    side = 1.0 if start_y < 0 else -1.0
    heading = side * ALIGNMENT_ANGLE
    approach = Arc(
        Pose(Point(0, start_y), 0), APPROACH_RADIUS * ALIGNMENT_ANGLE, side / APPROACH_RADIUS
    )
    distance = -approach.end.y / sin(heading)
    tangent = Line(approach.end, distance - PLATE_LENGTH)
    return ReleaseRoad(name, approach, tangent, Line(tangent.end, PLATE_LENGTH))


def release_geometry() -> tuple[ReleaseRoad, ReleaseRoad, float]:
    half_spacing = (BYPASS_Y - PLATFORM_Y) / 2
    platform = release_road("P", -half_spacing)
    bypass = release_road("R", half_spacing)
    pivot = platform.deck.end.point
    if pivot.distance_to(bypass.deck.end.point) > 1e-8 or abs(pivot.y) > 1e-8:
        raise ValueError("The two deck approaches do not share a pivot")

    # At every angle, longitudinal and transverse projections of the swept
    # rectangle are bounded by these distances from its pivot.
    lateral = PLATE_LENGTH * sin(ALIGNMENT_ANGLE) + PLATE_HALF_WIDTH
    reach = PLATE_LENGTH + PLATE_HALF_WIDTH * sin(ALIGNMENT_ANGLE)
    if lateral > MODULE_HALF_DEPTH or pivot.x - reach < 0:
        raise ValueError("Sector plate sweep exceeds the concealed module")
    if PLATE_LENGTH - 2 * END_SETBACK < RELEASE_REQUIRED:
        raise ValueError("The released locomotive does not fit the sector plate")
    return platform, bypass, pivot.x


def geometry_extent(
    plan: Plan, release: tuple[ReleaseRoad, ReleaseRoad, float]
) -> tuple[tuple[Point, ...], tuple[Point, ...], tuple[float, float, float, float]]:
    """Bound the whole curved scene, staging strip and release module."""
    platform, bypass, pivot = release
    mouth = plan.project(Point(plan.length, (PLATFORM_Y + BYPASS_Y) / 2))
    heading = plan.length / (2 * plan.scenic_radius)
    for road, lane in ((platform, PLATFORM_Y), (bypass, BYPASS_Y)):
        projected = local_point(mouth, heading, road.approach.start.point)
        if projected.distance_to(plan.project(Point(plan.length, lane))) > 1e-8:
            raise ValueError("Release module does not join the scenic track")
    rear = pivot + 30
    half = MODULE_HALF_DEPTH
    module = tuple(
        local_point(mouth, heading, Point(x, y))
        for x, y in ((0, -half), (rear, -half), (rear, half), (0, half), (0, -half))
    )
    first, last = plan.stage_endpoints(plan.stages[0])
    staging = tuple(
        local_point(origin, -heading, Point(0, offset))
        for origin, offset in ((first, -24), (last, -24), (last, 24), (first, 24), (first, -24))
    )
    width, depth = plan.board_extents()
    min_x = min(-width / 2, *(p.x for p in module + staging))
    max_x = max(width / 2, *(p.x for p in module + staging))
    min_y = min(0.0, *(p.y for p in module + staging))
    max_y = max(depth, *(p.y for p in module + staging))
    if max_y - min_y > 600:
        raise ValueError("Gallowgate exceeds 600 mm with staging and sector plate")
    return module, staging, (min_x, max_x, min_y, max_y)


def local_point(origin: Point, heading: float, point: Point) -> Point:
    return Point(
        origin.x + point.x * cos(heading) - point.y * sin(heading),
        origin.y + point.x * sin(heading) + point.y * cos(heading),
    )


def screen_path(points: tuple[Point, ...], project: ScreenProjection) -> str:
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in map(project, points))


def scene_path(points: tuple[Point, ...], plan: Plan, project: ScreenProjection) -> str:
    sampled = []
    for first, last in pairwise(points):
        count = max(1, ceil(first.distance_to(last) / 12))
        sampled.extend(
            Point(
                first.x + (last.x - first.x) * i / count, first.y + (last.y - first.y) * i / count
            )
            for i in range(count)
        )
    sampled.append(points[-1])
    return screen_path(tuple(plan.project(p) for p in sampled), project)


def filled(path: str, fill: str, stroke: str) -> str:
    return f'<path d="{path} Z" fill="{fill}" stroke="{stroke}" stroke-width="0.9"/>'


def draw_plan(
    plan: Plan,
    release: tuple[ReleaseRoad, ReleaseRoad, float],
    module: tuple[Point, ...],
    staging: tuple[Point, ...],
    extent: tuple[float, float, float, float],
) -> str:
    left, right, _, high = extent
    scale = 1180 / (right - left)

    def xy(point: Point) -> tuple[float, float]:
        return 58 + (point.x - left) * scale, 137 + (high - point.y) * scale

    def band(x0: float, x1: float, y0: float, y1: float) -> str:
        corners = Point(x0, y0), Point(x1, y0), Point(x1, y1), Point(x0, y1), Point(x0, y0)
        return scene_path(corners, plan, xy)

    pieces = [
        filled(band(0, plan.length, 0, plan.depth), "#e5e9d9", "#88917e"),
        filled(screen_path(staging, xy), "#e8e4d8", "#a19b8e"),
        filled(screen_path(module, xy), "#efdfcd", "#95785e"),
    ]
    for strip in plan.strips:
        pieces.append(filled(band(strip.x0, strip.x1, strip.y0, strip.y1), "#cbb28e", "#8f7859"))
    pieces.extend(rail(scene_path(run.points, plan, xy), INK, 2.1) for run in plan.runs)
    stage_start, stage_end = plan.stage_endpoints(plan.stages[0])
    pieces.append(rail(screen_path((stage_start, stage_end), xy), MUTED, 1.8, dash="5 4"))
    stage_x, stage_y = (round(q) for q in xy(stage_start))
    pieces.append(label(stage_x + 26, stage_y + 64, "C · 520 mm staging", "note"))

    mouth = plan.project(Point(plan.length, (PLATFORM_Y + BYPASS_Y) / 2))
    heading = plan.length / (2 * plan.scenic_radius)

    def release_xy(point: Point) -> tuple[float, float]:
        return xy(local_point(mouth, heading, point))

    for road, colour in zip(release[:2], (TEAL, COPPER), strict=True):
        pieces.extend(
            (
                rail(screen_path(road.approach.sample(), release_xy), INK, 2.1),
                rail(
                    screen_path((road.tangent.start.point, road.tangent.end.point), release_xy),
                    INK,
                    2.1,
                ),
                rail(
                    screen_path((road.deck.start.point, road.deck.end.point), release_xy),
                    colour,
                    2,
                    dash="4 3",
                ),
            )
        )

    for switch in plan.switches:
        x, y = (round(q) for q in xy(plan.project(switch.at)))
        pieces.extend(
            (
                dot(x, y, TEAL, 3),
                label(x - 3, y - 17, f"{switch.id} · B{switch.number}", "small", "middle"),
            )
        )
    for x, y, name, offset, size in (
        (1690, PLATFORM_Y, "P · passenger berth", 39, "note"),
        (1820, BYPASS_Y, "R · bypass", 17, "small"),
        (2080, PARCELS_Y, "G · parcels", 14, "small"),
        (2210, POCKET_Y, "H · shunter pocket", -28, "note"),
    ):
        px, py = (round(q) for q in xy(plan.project(Point(x, y))))
        pieces.append(label(px, py + offset, name, size, "middle"))
        if abs(offset) > 25:
            leader_start, leader_stop = (
                (py + 5, py + offset - 18) if offset > 0 else (py - 5, py + offset + 7)
            )
            pieces.append(rail(f"M {px} {leader_start} V {leader_stop}", MUTED, 0.9))
    platform = plan.roads[0]
    for station in (platform.start, platform.stop):
        tick = (Point(station, platform.y - 9), Point(station, platform.y + 9))
        pieces.append(rail(scene_path(tick, plan, xy), TEAL, 1.8))
    px, py = (round(q) for q in release_xy(Point(release[2] - 35, 0)))
    pieces.append(label(px, py - 55, "Concealed release", "note", "middle"))
    foot = round(153 + high * scale + 33)
    pieces.extend(
        (
            rail(
                f"M 58 {foot} h {200 * scale:.1f} m -{200 * scale:.1f} -4 v 8 m {200 * scale:.1f} -8 v 8",
                INK,
                1.3,
            ),
            label(round(69 + 200 * scale), foot + 5, "200 mm", "small"),
            label(
                275,
                foot + 5,
                f"Overall envelope {right - left:,.0f} × {high - extent[2]:.0f} mm",
                "note",
            ),
        )
    )
    return "".join(pieces)


def draw_release(release: tuple[ReleaseRoad, ReleaseRoad, float]) -> str:
    def xy(point: Point) -> tuple[float, float]:
        return 80 + 1.4 * point.x, 457 - 1.4 * point.y

    pieces = [
        panel(57, 363, 1182, 190),
        label(640, 405, "Two positions, one moving road", "heading"),
        label(640, 434, "1 · Uncouple and draw onto the plate from P.", "note"),
        label(640, 459, "2 · With the loco fully on deck, swing 16° to R.", "note"),
        label(640, 484, "3 · Reverse through R. Clear T1 before returning to P.", "note"),
        label(
            640, 520, "Plate deck 150 mm · usable 134 mm · 90 mm loco + 20 mm allowance", "small"
        ),
    ]
    for road, colour in zip(release[:2], (TEAL, COPPER), strict=True):
        pieces.extend(
            (
                rail(screen_path(road.approach.sample(), xy), INK, 2),
                rail(screen_path((road.tangent.start.point, road.tangent.end.point), xy), INK, 2),
                rail(
                    screen_path((road.deck.start.point, road.deck.end.point), xy),
                    colour,
                    3,
                    dash="7 4",
                ),
                label(85, round(xy(road.approach.start.point)[1]) - 9, road.name, "label"),
            )
        )
        px, py = (round(q) for q in xy(road.deck.start.point))
        pieces.append(dot(px, py, colour, 4))
    x, y = (round(q) for q in xy(Point(release[2], 0)))
    pieces.extend((dot(x, y, INK, 4), label(x + 10, y + 5, "Pivot", "small")))
    return "".join(pieces)


def main() -> None:
    data = json.loads((ASSETS / "futers-b-turnouts.json").read_text(encoding="utf-8"))
    templates = {
        row["number"]: Template(
            row["number"], row["minimum_radius_mm"], tuple(Point(*p) for p in row["branch_xy_mm"])
        )
        for row in data["turnouts"]
    }
    plan = station_plan(templates)
    plan.verify()
    staging_clear = plan.stages[0].length + (plan.switches[0].at.x - 20) * plan.scale_at(PLATFORM_Y)
    if staging_clear < RELEASE_REQUIRED:
        raise ValueError("The released locomotive cannot reverse clear of T1")
    release = release_geometry()
    module, staging, extent = geometry_extent(plan, release)
    write(
        "futers-gallowgate.svg",
        1296,
        577,
        plan.name,
        f"{plan.subtitle} · 00-BF · R{plan.scenic_radius:,.0f} datum",
        draw_plan(plan, release, module, staging, extent) + draw_release(release),
    )
    width, depth = extent[1] - extent[0], extent[3] - extent[2]
    minimum_radius = min(plan.minimum_radius_bound(), APPROACH_RADIUS)
    print(
        f"Gallowgate: overall {width:.1f} × {depth:.1f} mm, minimum radius ≥{minimum_radius:.1f} mm"
    )
    for road in plan.roads:
        print(f"  {road.name}: {plan.standing_length(road):.1f} mm, requires {road.required:g}")
    print(f"  Staging reversal clear of T1: {staging_clear:.1f} mm, requires {RELEASE_REQUIRED:g}")
    print(f"  Sector plate: {PLATE_LENGTH - 2 * END_SETBACK:.1f} mm, requires {RELEASE_REQUIRED:g}")


if __name__ == "__main__":
    main()
