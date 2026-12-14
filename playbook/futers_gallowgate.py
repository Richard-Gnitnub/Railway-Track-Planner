"""Generate the curved Gallowgate planning example and verify its release geometry."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from math import atan, cos, isclose, radians, sin

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, branch, horizontal
from futers_worked import Template
from illustrations import COPPER, INK, TEAL, dot, label, panel, rail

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
            Road("P · platform", PLATFORM_Y, 1500.0, 2390.0, 500.0),
            Road("R · bypass", BYPASS_Y, parcels_start + 8, end, RELEASE_REQUIRED),
            Road("G · parcels", PARCELS_Y, pocket_start, 2435.0, 195.0),
            Road("H · shunter pocket", POCKET_Y, pocket_start, 2370.0, RELEASE_REQUIRED),
            Road(
                "Parcels reversing lead",
                PARCELS_Y,
                parcels_start + 8,
                third.x - 8,
                RELEASE_REQUIRED,
            ),
        ),
        (Stage("C", PLATFORM_Y, 520.0),),
        (Strip("Platform", 1490.0, 2420.0, 17.0, 34.0),),
    )


def release_road(name: str, start_y: float) -> ReleaseRoad:
    side = 1.0 if start_y < 0 else -1.0
    heading = side * ALIGNMENT_ANGLE
    approach = Arc(
        Pose(Point(0, start_y), 0), APPROACH_RADIUS * ALIGNMENT_ANGLE, side / APPROACH_RADIUS
    )
    distance = -approach.end.y / sin(heading)
    if distance <= PLATE_LENGTH:
        raise ValueError("Approach leaves insufficient straight length for the sector plate")
    tangent = Line(approach.end, distance - PLATE_LENGTH)
    return ReleaseRoad(name, approach, tangent, Line(tangent.end, PLATE_LENGTH))


def release_geometry() -> tuple[ReleaseRoad, ReleaseRoad, float]:
    if APPROACH_RADIUS < 500:
        raise ValueError("The concealed approach fails the 500 mm running radius")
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
    from futers_studies import main as run_studies

    run_studies()


if __name__ == "__main__":
    main()
