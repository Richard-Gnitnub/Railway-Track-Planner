"""The measured Fisherrow preview and reusable regular-vee connections."""

from __future__ import annotations

from math import atan, atan2, cos, isclose, pi, sin, tan

from futers_curve_geometry import Plan, Road, Run, Stage, Switch, branch, horizontal
from futers_worked import Template

from railway_track_planner.geometry import Arc, Line, Point, Pose

FISHERROW_CLEAR_TOE_SETBACK = 20.0
FISHERROW_REVERSAL_REQUIRED = 370.0


def regular_crossover(
    template: Template, first: Point, destination_y: float
) -> tuple[Point, tuple[Run, Run, Run]]:
    """Join opposing regular vees by their common developed tangent."""
    angle = atan(1 / template.number)
    exit_point = template.branch[-1]
    separation = destination_y - first.y
    if separation <= 2 * exit_point.y:
        raise ValueError("Crossover does not have room between its exit datums")
    intercept = exit_point.x - exit_point.y / tan(angle)
    second = Point(first.x + 2 * intercept + separation / tan(angle), destination_y)
    first_branch = branch(template, Pose(first, 0))
    second_branch = branch(template, Pose(second, pi))
    first_exit, second_exit = first_branch.points[-1], second_branch.points[-1]
    heading = atan2(second_exit.y - first_exit.y, second_exit.x - first_exit.x)
    if not isclose(heading, angle, abs_tol=1e-8):
        raise ValueError("Crossover exit tangents failed to meet")
    return second, (first_branch, Run((first_exit, second_exit)), second_branch)


def parallel_return(
    template: Template, toe: Point, target_y: float, radius: float
) -> tuple[Pose, tuple[Run, Run, Run]]:
    """Match the turnout exit to a parallel road with a tangent and a return arc."""
    diverge = branch(template, Pose(toe, 0))
    exit_point = diverge.points[-1]
    angle = atan(1 / template.number)
    remaining = target_y - exit_point.y - radius * (1 - cos(angle))
    tangent_length = remaining / sin(angle)
    if tangent_length <= 0:
        raise ValueError("Parallel return has no room for a tangent")
    tangent = Line(Pose(exit_point, angle), tangent_length)
    curve = Arc(tangent.end, radius * angle, -1 / radius)
    if not isclose(curve.end.y, target_y, abs_tol=1e-8) or not isclose(
        curve.end.heading, 0, abs_tol=1e-8
    ):
        raise ValueError("Return arc missed the parallel road")
    return curve.end, (
        diverge,
        Run((tangent.start.point, tangent.end.point)),
        Run(curve.sample(6), radius),
    )


def fisherrow_reversal_length(plan: Plan) -> float:
    """Usable lead to a provisional clearance mark on C before turnout T1."""
    stage = plan.stages[0]
    clear_station = plan.switches[0].at.x - FISHERROW_CLEAR_TOE_SETBACK
    return stage.length + clear_station * plan.scale_at(stage.y)


def fisherrow(templates: dict[int, Template]) -> Plan:
    """Three goods roads and a loco-only pocket on Fisherrow's operating graph."""
    b6, b8 = templates[6], templates[8]
    goods1_y, goods2_y, exchange_y = 60.0, 110.0, 160.0
    first = Point(130.0, goods1_y)
    second = Point(500.0, goods1_y)
    third, crossover = regular_crossover(b6, first, exchange_y)
    parallel, diverge = parallel_return(b8, second, goods2_y, 680.0)
    berth_limit = parallel.x + 15
    if berth_limit <= third.x + 60:
        raise ValueError("The Fisherrow berth limit fouls the crossover")

    stop = 1680.0
    pocket_stop, pocket_limit = 410.0, 520.0
    plan = Plan(
        "Fisherrow Yard",
        "Two locomotives hand over wagons across three goods roads",
        1700.0,
        220.0,
        3200.0,
        exchange_y,
        (
            horizontal(0, stop, goods1_y),
            *crossover,
            horizontal(pocket_stop, stop, exchange_y),
            *diverge,
            horizontal(parallel.x, stop, goods2_y),
        ),
        (Switch("T1", 6, first), Switch("T2", 8, second), Switch("T3", 6, third)),
        (
            Road("G1", goods1_y, berth_limit, stop, 370.0),
            Road("G2", goods2_y, berth_limit, stop, 370.0),
            Road("X", exchange_y, berth_limit, stop, 370.0),
            Road("H", exchange_y, pocket_limit, pocket_stop, 100.0),
        ),
        (Stage("C", goods1_y, 520.0),),
        (),
    )
    if fisherrow_reversal_length(plan) < FISHERROW_REVERSAL_REQUIRED:
        raise ValueError("Fisherrow approach cannot hold the reversing cut clear of T1")
    return plan
