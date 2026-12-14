"""Dimensioned Ashleigh and Glen Bogle arrangements in model millimetres."""

from dataclasses import dataclass
from math import atan, cos, isclose, pi, sin, tan

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, branch, horizontal
from futers_worked import Template

from railway_track_planner.geometry import Arc, Line, Point, Pose

RETURN_RADIUS = 720.0
TRAVERSER_PITCH = 50.0
TRAVERSER_SIDE_MARGIN = 20.0
TRAVERSER_END_MARGIN = 20.0


def _return_to_parallel(template: Template, toe: Pose, y: float) -> tuple[Pose, tuple[Run, ...]]:
    """Take a regular vee through its exit tangent and one return curve."""
    offset = y - toe.y
    hand = 1 if offset * cos(toe.heading) > 0 else -1
    turnout = branch(template, toe, hand)
    angle = atan(1 / template.number)
    rise = abs(offset) - template.branch[-1].y - RETURN_RADIUS * (1 - cos(angle))
    exit_pose = Pose(turnout.points[-1], toe.heading + hand * angle)
    tangent = Line(exit_pose, rise / sin(angle))
    curve = Arc(tangent.end, RETURN_RADIUS * angle, -hand / RETURN_RADIUS)
    if not isclose(curve.end.y, y, abs_tol=1e-8):
        raise ValueError("Turnout return curve missed its parallel road")
    return curve.end, (
        turnout,
        Run((tangent.start.point, tangent.end.point)),
        Run(curve.sample(6), RETURN_RADIUS),
    )


def _release_crossover(
    template: Template, first: Point, platform_y: float
) -> tuple[Point, tuple[Run, ...]]:
    """Oppose two identical vees and join their collinear exit tangents."""
    slope = tan(atan(1 / template.number))
    tip = template.branch[-1]
    advance = 2 * (tip.x - tip.y / slope) + (platform_y - first.y) / slope
    last = Point(first.x + advance, platform_y)
    outgoing = branch(template, Pose(first, 0))
    incoming = branch(template, Pose(last, pi))
    source, target = outgoing.points[-1], incoming.points[-1]
    if target.x <= source.x or not isclose(target.y - source.y, slope * (target.x - source.x)):
        raise ValueError("Release crossover exit tangents failed to meet")
    return last, (outgoing, Run((source, target)), incoming)


def ashleigh(templates: dict[int, Template]) -> Plan:
    """Single approach, platform/bypass crossover, cattle dock and goods siding."""
    platform, bypass, goods = 125.0, 65.0, 200.0
    goods_toe = Point(95, platform)
    loop_toe = Point(420, platform)
    cross_toe = Point(1150, bypass)
    goods_join, goods_runs = _return_to_parallel(templates[7], Pose(goods_toe, 0), goods)
    bypass_join, bypass_runs = _return_to_parallel(templates[6], Pose(loop_toe, 0), bypass)
    release_toe, crossover_runs = _release_crossover(templates[8], cross_toe, platform)
    goods_stop, platform_stop, cattle_stop = 1420, 2010, 1980
    clear_left, clear_right = 930, release_toe.x - 440
    cattle_clear = cross_toe.x + 440
    return Plan(
        "Ashleigh",
        "Branch terminus with a cattle dock and far-end release crossover",
        2060,
        272,
        5500,
        goods,
        (
            horizontal(0, platform_stop, platform),
            horizontal(goods_join.x, goods_stop, goods),
            horizontal(bypass_join.x, cattle_stop, bypass),
            *goods_runs,
            *bypass_runs,
            *crossover_runs,
        ),
        (
            Switch("T1", 7, goods_toe),
            Switch("T2", 6, loop_toe),
            Switch("T3", 8, cross_toe),
            Switch("T4", 8, release_toe),
        ),
        (
            Road("Goods siding", goods, goods_join.x + 25, goods_stop, 200),
            Road("P · platform", platform, clear_left, clear_right, 320),
            Road("H · release lead", platform, release_toe.x + 38, platform_stop, 110),
            Road("D · cattle dock", bypass, cattle_clear, cattle_stop, 170),
            Road("C · near release", platform, loop_toe.x - 50, 160, 110),
        ),
        (Stage("C · staging", platform, 460),),
        (
            Strip("Platform", 960, clear_right - 20, 150, 176),
            Strip("Cattle dock", cattle_clear + 15, cattle_stop, 18, 40),
        ),
    )


def _traverser_point(plan: Plan, station: float, offset: float) -> Point:
    mouth = plan.stage_endpoints(plan.stages[0])[1]
    angle = -plan.length / (2 * plan.scenic_radius)
    return Point(
        mouth.x - station * cos(angle) - offset * sin(angle),
        mouth.y - station * sin(angle) + offset * cos(angle),
    )


def glen_traverser_positions(
    plan: Plan,
) -> tuple[tuple[tuple[Point, Point], ...], ...]:
    """World track endpoints for each of the three locked positions."""
    offsets = (-TRAVERSER_PITCH, 0.0, TRAVERSER_PITCH)
    return tuple(
        tuple(
            (
                _traverser_point(plan, plan.stages[0].length, travel + road),
                _traverser_point(plan, 0.0, travel + road),
            )
            for road in offsets
        )
        for travel in offsets
    )


def glen_traverser_envelope(plan: Plan) -> tuple[Point, ...]:
    """World outline of the swept deck, including transverse and end margins."""
    extent = 2 * TRAVERSER_PITCH + TRAVERSER_SIDE_MARGIN
    end = plan.stages[0].length + TRAVERSER_END_MARGIN
    outline = ((0, -extent), (end, -extent), (end, extent), (0, extent), (0, -extent))
    return tuple(_traverser_point(plan, station, offset) for station, offset in outline)


@dataclass(frozen=True)
class GlenBoglePlan(Plan):
    def overall_depth(self) -> float:
        envelope = glen_traverser_envelope(self)
        board_depth = self.board_extents()[1]
        return max(board_depth, *(point.y for point in envelope)) - min(
            0.0, *(point.y for point in envelope)
        )


def glen_bogle(templates: dict[int, Template]) -> Plan:
    """A four-turnout loop and goods arrangement with a three-road traverser."""
    platform, bypass, goods, branch_goods = 205.0, 130.0, 75.0, 20.0
    loop_toe = Point(180, platform)
    release_toe = Point(2450, platform)
    goods_toe = Point(980, bypass)
    branch_toe = Point(1540, goods)
    near_join, near_runs = _return_to_parallel(templates[6], Pose(loop_toe, 0), bypass)
    far_join, far_runs = _return_to_parallel(templates[6], Pose(release_toe, pi), bypass)
    goods_join, goods_runs = _return_to_parallel(templates[7], Pose(goods_toe, 0), goods)
    branch_join, branch_runs = _return_to_parallel(templates[8], Pose(branch_toe, 0), branch_goods)
    release_stop, head_stop, branch_stop = 2620, 2540, 2535
    return GlenBoglePlan(
        "Glen Bogle",
        "Four turnouts, a passenger loop, two goods roads and a three-road traverser",
        2660,
        285,
        7000,
        platform,
        (
            horizontal(0, release_stop, platform),
            horizontal(near_join.x, far_join.x, bypass),
            horizontal(goods_join.x, head_stop, goods),
            horizontal(branch_join.x, branch_stop, branch_goods),
            *near_runs,
            *far_runs,
            *goods_runs,
            *branch_runs,
        ),
        (
            Switch("T1", 6, loop_toe),
            Switch("T2", 6, release_toe),
            Switch("T3", 7, goods_toe),
            Switch("T4", 8, branch_toe),
        ),
        (
            Road("P · platform", platform, near_join.x, far_join.x, 430),
            Road("H · release lead", platform, release_toe.x + 40, release_stop, 110),
            Road("G1 · goods", goods, branch_join.x, head_stop, 310),
            Road("G2 · goods", branch_goods, branch_join.x, branch_stop, 310),
            Road("C · near release", platform, loop_toe.x - 45, 0, 110),
        ),
        (Stage("C · traverser", platform, 500),),
        (
            Strip("Platform", 830, 1710, 229, 261),
            Strip("Goods platform", 2210, 2490, 101, 132),
        ),
    )
