"""Haymarket-inspired terminal with two staging feeds and a lower release stub."""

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
    tangent = Line(curve.end, (receiving_y - curve.end.y) / sin(target_heading))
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
    fork_angle = atan(1 / 6) / 2
    fork = Pose(Point(240.0, 160.0), -fork_angle)
    approach_radius = 2000.0
    approach_start = Point(
        fork.x - approach_radius * sin(fork_angle),
        fork.y + approach_radius * (1 - cos(fork_angle)),
    )
    approach_arc = Arc(Pose(approach_start, 0), approach_radius * fork_angle, -1 / approach_radius)
    fork_branch = branch(templates[6], fork)
    fork_normal = Line(fork, 300.0)

    upper, upper_runs = _platform_connection(
        Pose(fork_branch.points[-1], fork_angle), templates[7], 1, UPPER_Y
    )
    lower, lower_runs = _platform_connection(fork_normal.end, templates[8], -1, LOWER_Y)
    island_start = upper.x + STANDING_ALLOWANCE
    stub_stop, stub_clear = 275.0, 405.0
    return Plan(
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
            Run(approach_arc.sample(6), approach_radius),
            Run(fork_normal.sample(6)),
            fork_branch,
            *upper_runs,
            *lower_runs,
        ),
        switches=(
            Switch("W1", 6, fork.point),
            Switch("W2", 7, upper.point),
            Switch("W3", 8, lower.point),
        ),
        roads=(
            Road("P1", UPPER_Y, upper.x + STANDING_ALLOWANCE, STOP_X, 500.0),
            Road("P2", LOWER_Y, lower.x + STANDING_ALLOWANCE, STOP_X, 500.0),
            Road("H", LOWER_Y, stub_clear, stub_stop, 110.0),
        ),
        stages=(Stage("C1", UPPER_Y, 520.0), Stage("C2", approach_start.y, 520.0)),
        strips=(Strip("Island platform", island_start, STOP_X, 139.0, 181.0),),
    )
