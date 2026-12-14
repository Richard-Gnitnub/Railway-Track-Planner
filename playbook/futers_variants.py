"""Dimensioned descendants of Victoria Park and Newcastle Haymarket."""

from __future__ import annotations

from math import acos, atan, cos, isclose, pi, sin, tan

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, branch, horizontal
from futers_haymarket import _platform_connection
from futers_worked import Template

from railway_track_planner.geometry import Arc, Line, Point, Pose


def _parallel_branch(
    template: Template, toe: Point, target_y: float, radius: float
) -> tuple[float, tuple[Run, ...]]:
    hand = 1 if target_y > toe.y else -1
    heading = hand * atan(1 / template.number)
    diverge = branch(template, Pose(toe, 0), hand=hand)
    exit_point = diverge.points[-1]
    arc_offset = hand * radius * (1 - cos(heading))
    tangent = Line(Pose(exit_point, heading), (target_y - exit_point.y - arc_offset) / sin(heading))
    curve = Arc(tangent.end, radius * abs(heading), -hand / radius)
    if not isclose(curve.end.y, target_y, abs_tol=1e-8) or not isclose(
        curve.end.heading, 0, abs_tol=1e-8
    ):
        raise ValueError("Victoria Park branch missed the parallel alignment")
    return curve.end.x, (diverge, Run(tangent.sample(6)), Run(curve.sample(6), radius))


def double_track(templates: dict[int, Template]) -> Plan:
    """Extend Victoria Park's pilot pocket to C2 and put the pilot on its own spur."""
    b6, b8 = templates[6], templates[8]
    y_pilot, y_c1, y_c2, y_short, y_long = 24.0, 74.0, 124.0, 136.0, 212.0
    pilot_toe = Point(155, y_c1)
    first_toe = Point(560, y_c1)
    short_toe = Point(920, y_c1)

    # Reflect the regular vee about the crossover centre so its exits share one bearing.
    theta = atan(1 / b6.number)
    exit_point = b6.branch[-1]
    intercept = exit_point.x - exit_point.y / tan(theta)
    long_toe = Point(first_toe.x + 2 * intercept + (y_long - y_c1) / tan(theta), y_long)
    first_branch = branch(b6, Pose(first_toe, 0))
    long_branch = branch(b6, Pose(long_toe, pi))
    crossover = Run((first_branch.points[-1], long_branch.points[-1]))
    first_exit, last_exit = crossover.points
    if last_exit.x <= first_exit.x or not isclose(
        (last_exit.y - first_exit.y) / (last_exit.x - first_exit.x), tan(theta), abs_tol=1e-8
    ):
        raise ValueError("Victoria Park crossover exit tangents failed to meet")

    # Ease C2 away from the 50 mm entry spacing before the long platform.
    slew_start = Point(205, y_c2)
    slew_radius = 1500.0
    sweep = acos(1 - (y_long - y_c2) / (2 * slew_radius))
    outward = Arc(Pose(slew_start, 0), slew_radius * sweep, 1 / slew_radius)
    return_arc = Arc(outward.end, slew_radius * sweep, -1 / slew_radius)
    if not isclose(return_arc.end.y, y_long, abs_tol=1e-8) or not isclose(
        return_arc.end.heading, 0, abs_tol=1e-8
    ):
        raise ValueError("Victoria Park approach slew missed the long platform alignment")

    pilot_clear, pilot_runs = _parallel_branch(b8, pilot_toe, y_pilot, 800)
    short_clear, short_runs = _parallel_branch(b8, short_toe, y_short, 800)
    stop_pilot, stop_short, stop_long, stop_parcels = 880.0, 2010.0, 2180.0, 1970.0
    clear_long = long_toe.x + 65
    return Plan(
        name="Victoria Park with two approaches",
        subtitle="Two staging roads, two passenger faces, parcels and a separate pilot spur",
        length=2200,
        depth=286,
        scenic_radius=4300,
        datum_y=y_long,
        runs=(
            horizontal(0, stop_parcels, y_c1),
            *pilot_runs,
            horizontal(pilot_clear, stop_pilot, y_pilot),
            first_branch,
            crossover,
            long_branch,
            horizontal(0, slew_start.x, y_c2),
            Run(outward.sample(6), slew_radius),
            Run(return_arc.sample(6), slew_radius),
            horizontal(return_arc.end.x, stop_long, y_long),
            *short_runs,
            horizontal(short_clear, stop_short, y_short),
        ),
        switches=(
            Switch("T1", 6, first_toe),
            Switch("T2", 8, short_toe),
            Switch("T3", 6, long_toe),
            Switch("T4", 8, pilot_toe),
        ),
        roads=(
            Road("Parcels", y_c1, short_clear + 20, stop_parcels, 220),
            Road("P2", y_short, short_clear + 20, stop_short, 340),
            Road("P3", y_long, clear_long, stop_long, 500),
            Road("Pilot spur", y_pilot, pilot_clear + 12, stop_pilot, 110),
            Road("Pilot reversal", y_c1, pilot_toe.x - 40, 0, 110),
        ),
        stages=(Stage("C1", y_c1, 520), Stage("C2", y_c2, 520)),
        strips=(
            Strip("Parcels", short_clear + 35, stop_parcels, 26, 51),
            Strip("P2 platform", short_clear + 35, stop_short, 159, 189),
            Strip("P3 platform", clear_long + 15, stop_long, 235, 269),
        ),
    )


def _tram_fork(toe: Point, side: int) -> tuple[Pose, tuple[Run, ...]]:
    # The crossing lies on the tangents of an unhanded, split-deflection Y.
    radius = 1100.0
    half_angle = atan(1 / 6) / 2
    bend = Arc(Pose(toe, 0), radius * half_angle, side / radius)
    tangent = Line(bend.end, 75)
    gauge = 16.5
    offset = abs(bend.end.y - toe.y)
    to_crossing = (gauge * cos(half_angle) / 2 - offset) / sin(half_angle)
    if not 0 < to_crossing < tangent.length or not isclose(
        1 / tan(2 * abs(tangent.end.heading)), 6, abs_tol=1e-8
    ):
        raise ValueError("Tram fork tangents do not contain the nominal 1:6 crossing")
    return tangent.end, (Run(bend.sample(4), radius), Run(tangent.sample(6)))


def tram_terminal(templates: dict[int, Template]) -> Plan:
    """Two outer leads and a central symmetrical approach to the two tram berths."""
    y_upper, y_centre, y_lower = 195.0, 135.0, 75.0
    toe = Point(225, y_centre)
    upper_end, upper_fork = _tram_fork(toe, 1)
    lower_end, lower_fork = _tram_fork(toe, -1)
    upper, upper_runs = _platform_connection(upper_end, templates[8], 1, y_upper)
    lower, lower_runs = _platform_connection(lower_end, templates[8], -1, y_lower)
    if not isclose(upper.x, lower.x, abs_tol=1e-8):
        raise ValueError("Tram berths missed the symmetrical throat alignment")

    stop = 1375.0
    berth_start = upper.x + 60
    return Plan(
        name="Newcastle Haymarket tram terminal",
        subtitle="Two direct leads and a central symmetrical fork for self-propelled trams",
        length=1390,
        depth=265,
        scenic_radius=3800,
        datum_y=y_upper,
        runs=(
            horizontal(0, stop, y_upper),
            horizontal(0, stop, y_lower),
            horizontal(0, toe.x, y_centre),
            *upper_fork,
            *lower_fork,
            *upper_runs,
            *lower_runs,
        ),
        switches=(
            Switch("T1", 8, upper.point),
            Switch("T2", 8, lower.point),
            Switch("T3", "Y 1:6", toe),
        ),
        roads=(
            Road("P1", y_upper, berth_start, stop, 135),
            Road("P2", y_lower, berth_start, stop, 135),
            Road("C reversal", y_centre, toe.x - 50, 0, 135),
        ),
        stages=(
            Stage("Upper lead", y_upper, 200),
            Stage("C", y_centre, 200),
            Stage("Lower lead", y_lower, 200),
        ),
        strips=(
            Strip("P1 platform", berth_start + 10, stop, 218, 245),
            Strip("P2 platform", berth_start + 10, stop, 25, 52),
        ),
    )
