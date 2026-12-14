"""Haymarket-inspired terminal with two staging feeds and a lower release stub."""

from itertools import pairwise
from math import atan, cos, pi, sin

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, branch, horizontal
from futers_worked import Template

from railway_track_planner.geometry import Arc, Line, Point, Pose

CONNECTOR_RADIUS = 650.0
ENTRY_TANGENT = 50.0
UPPER_Y = 225.0
LOWER_Y = 95.0
BOARD_LENGTH = 1750.0
STOP_X = BOARD_LENGTH - 20
STANDING_ALLOWANCE = 60.0
HAYMARKET_REVERSAL_REQUIRED = 500.0
REVERSAL_CLEAR_TOE_SETBACK = 20.0
APPROACH_RADIUS = 2000.0
FORK_ANGLE = atan(1 / 6) / 2
FORK_TOE = Pose(Point(240.0, 160.0), -FORK_ANGLE)


def _staging_approach() -> Arc:
    approach_start = Point(
        FORK_TOE.x - APPROACH_RADIUS * sin(FORK_ANGLE),
        FORK_TOE.y + APPROACH_RADIUS * (1 - cos(FORK_ANGLE)),
    )
    return Arc(Pose(approach_start, 0), APPROACH_RADIUS * FORK_ANGLE, -1 / APPROACH_RADIUS)


def haymarket_reversal_length(plan: Plan) -> float:
    """Length along C2 from its outer end to a provisional mark clear of W1."""
    approach = _staging_approach()
    arc_points = tuple(map(plan.project, approach.sample(2)))
    scenic_straight = approach.start.x * plan.scale_at(approach.start.y)
    curved_length = sum(a.distance_to(b) for a, b in pairwise(arc_points))
    return plan.stages[1].length + scenic_straight + curved_length - REVERSAL_CLEAR_TOE_SETBACK


def _platform_connection(
    start: Pose, template: Template, side: int, platform_y: float
) -> tuple[Pose, tuple[Run, ...]]:
    """Find a trailing turnout by joining to its branch on the exit bearing."""
    target_heading = side * atan(1 / template.number)
    entry = Line(start, ENTRY_TANGENT)
    sweep = target_heading - start.heading
    curve = Arc(entry.end, CONNECTOR_RADIUS * abs(sweep), side / CONNECTOR_RADIUS)
    tip = template.branch[-1]
    receiving_y = platform_y - side * tip.y
    tangent_length = (receiving_y - curve.end.y) / sin(target_heading)
    if tangent_length <= 0:
        raise ValueError("Haymarket connector has no room for a turnout exit tangent")
    tangent = Line(curve.end, tangent_length)
    toe = Pose(Point(tangent.end.x + tip.x, platform_y), pi)
    receiving_branch = branch(template, toe, hand=side)
    if receiving_branch.points[-1].distance_to(tangent.end.point) > 1e-8:
        raise ValueError("Haymarket connector missed its trailing turnout")
    return toe, (
        Run(entry.sample(6)),
        Run(curve.sample(6), CONNECTOR_RADIUS),
        Run(tangent.sample(6)),
        receiving_branch,
    )


def haymarket(templates: dict[int, Template]) -> Plan:
    """Draw the planning centre-lines before laying them around the scenic arc."""
    approach_arc = _staging_approach()
    approach_start = approach_arc.start.point
    fork_branch = branch(templates[6], FORK_TOE)
    fork_normal = Line(FORK_TOE, 300.0)

    upper, upper_runs = _platform_connection(
        Pose(fork_branch.points[-1], FORK_ANGLE), templates[7], 1, UPPER_Y
    )
    lower, lower_runs = _platform_connection(fork_normal.end, templates[8], -1, LOWER_Y)
    island_start = upper.x + STANDING_ALLOWANCE
    stub_stop, stub_clear = 275.0, 405.0
    plan = Plan(
        name="Newcastle Haymarket",
        subtitle="Two staging feeds, an island platform and a locomotive stub",
        length=BOARD_LENGTH,
        depth=320.0,
        scenic_radius=3400.0,
        datum_y=UPPER_Y,
        runs=(
            horizontal(0, STOP_X, UPPER_Y),
            horizontal(stub_stop, STOP_X, LOWER_Y),
            horizontal(0, approach_start.x, approach_start.y),
            Run(approach_arc.sample(6), APPROACH_RADIUS),
            Run(fork_normal.sample(6)),
            fork_branch,
            *upper_runs,
            *lower_runs,
        ),
        switches=(
            Switch("W1", 6, FORK_TOE.point),
            Switch("W2", 7, upper.point),
            Switch("W3", 8, lower.point),
        ),
        roads=(
            Road("P1", UPPER_Y, upper.x + STANDING_ALLOWANCE, STOP_X, 500.0),
            Road("P2", LOWER_Y, lower.x + STANDING_ALLOWANCE, STOP_X, 500.0),
            Road("H", LOWER_Y, stub_clear, stub_stop, 110.0),
        ),
        stages=(Stage("C1", UPPER_Y, 520.0), Stage("C2", approach_start.y, 520.0)),
        strips=(Strip("Island platform", island_start, STOP_X, 119.0, 201.0),),
    )
    if haymarket_reversal_length(plan) < HAYMARKET_REVERSAL_REQUIRED:
        raise ValueError("Haymarket C2 cannot hold the reversing set clear of W1")
    return plan
