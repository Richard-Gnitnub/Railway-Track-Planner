"""An original 00-BF Minories adaptation with an outside double slip."""

from __future__ import annotations

from dataclasses import dataclass
from math import acos, atan, cos, degrees, isclose, sin, tan

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, horizontal
from futers_worked import Template
from futers_yard import parallel_return

from railway_track_planner.geometry import Arc, Line, Point, Pose

SLIP_LINKS = (
    ("A", "DS"),
    ("D", "DS"),
    ("DS", "P1"),
    ("DS", "T"),
    ("T", "P2"),
    ("T", "P3"),
)

SLIP_CENTRE = Point(790.0, 90.0)
SWITCH_HALF_SPAN = 400.0
DIAMOND_RATIO = 6.0
HALF_ANGLE = atan(1 / DIAMOND_RATIO) / 2
GAUGE = 16.5
SLIP_RADIUS = 850.0
LEAD_RADIUS = 900.0
ROAD_OFFSET = 30.0


@dataclass(frozen=True)
class SlipGeometry:
    diamond_angle_deg: float
    outside_crossing_ratio: float
    switch_span_mm: float
    diamond_vee_span_mm: float
    vee_separation_mm: float
    core_gauge_margin_mm: float


def slip_geometry() -> SlipGeometry:
    """Read the gauge-face envelopes before fitting detailed slips in TrackTemplate."""
    tangent_offset = SWITCH_HALF_SPAN * tan(HALF_ANGLE) - SLIP_RADIUS * (1 - cos(HALF_ANGLE))
    diamond_vee = GAUGE / (2 * sin(HALF_ANGLE))
    gauge_at_vee = GAUGE / (2 * cos(HALF_ANGLE))
    outside_vee = (tangent_offset - GAUGE / 2 - gauge_at_vee) / tan(HALF_ANGLE)
    tangent_begin = SWITCH_HALF_SPAN - SLIP_RADIUS * sin(HALF_ANGLE)

    # Over the full acute-vee span the nearest slip centreline is at the same
    # radial section. Subtract both half gauges for a conservative margin.
    core_margin = tangent_offset - gauge_at_vee - GAUGE
    if not 0 < diamond_vee < outside_vee < tangent_begin < SWITCH_HALF_SPAN:
        raise ValueError("Outside slip vees do not lie between the diamond and the slip switches")
    if core_margin <= 0:
        raise ValueError("An outside slip rail envelope enters the diamond core")
    return SlipGeometry(
        degrees(2 * HALF_ANGLE),
        1 / tan(HALF_ANGLE),
        2 * SWITCH_HALF_SPAN,
        2 * diamond_vee,
        outside_vee - diamond_vee,
        core_margin,
    )


def _reflect(point: Point) -> Point:
    return Point(2 * SLIP_CENTRE.x - point.x, point.y)


def _require_pose(end: Pose, point: Point, heading: float) -> None:
    if end.point.distance_to(point) > 1e-8 or not isclose(end.heading, heading, abs_tol=1e-8):
        raise ValueError("Double slip centre-lines miss or kink at their join")


def _legs(side: int) -> tuple[float, tuple[Run, ...], tuple[Run, ...], Run, tuple[Run, ...]]:
    """Join one through diamond road and one outside slip to their four matching leads."""
    toe_offset = SWITCH_HALF_SPAN * tan(HALF_ANGLE)
    west = Point(SLIP_CENTRE.x - SWITCH_HALF_SPAN, SLIP_CENTRE.y + side * toe_offset)
    east = _reflect(west)
    opposite_east = Point(east.x, SLIP_CENTRE.y - side * toe_offset)
    heading = -side * HALF_ANGLE
    diagonal = Line(Pose(west, heading), west.distance_to(opposite_east))
    _require_pose(diagonal.end, opposite_east, heading)
    _require_pose(diagonal.pose_at(diagonal.length / 2), SLIP_CENTRE, heading)

    outer_start = Arc(Pose(west, heading), SLIP_RADIUS * HALF_ANGLE, side / SLIP_RADIUS)
    common_tangent = Point(
        west.x + SLIP_RADIUS * sin(HALF_ANGLE),
        west.y - side * SLIP_RADIUS * (1 - cos(HALF_ANGLE)),
    )
    _require_pose(outer_start.end, common_tangent, 0)
    outer_end = Arc(Pose(_reflect(common_tangent), 0), SLIP_RADIUS * HALF_ANGLE, side / SLIP_RADIUS)
    _require_pose(outer_end.end, east, side * HALF_ANGLE)

    # An outward and inward arc fit the change from the 60 mm parallel leads
    # to the wider, converging switch ports. The opposite end is reflected.
    shift = toe_offset - ROAD_OFFSET
    initial = acos((1 + cos(HALF_ANGLE) - shift / LEAD_RADIUS) / 2)
    start_x = west.x - LEAD_RADIUS * (2 * sin(initial) + sin(HALF_ANGLE))
    start = Point(start_x, SLIP_CENTRE.y + side * ROAD_OFFSET)
    easing = Arc(Pose(start, 0), LEAD_RADIUS * initial, side / LEAD_RADIUS)
    closing = Arc(easing.end, LEAD_RADIUS * (initial + HALF_ANGLE), -side / LEAD_RADIUS)
    _require_pose(closing.end, west, heading)
    approach = (Run(easing.sample(4), LEAD_RADIUS), Run(closing.sample(4), LEAD_RADIUS))
    exit_runs = tuple(
        Run(tuple(_reflect(point) for point in reversed(run.points)), run.minimum_radius)
        for run in reversed(approach)
    )
    outside = (
        Run(outer_start.sample(4), SLIP_RADIUS),
        Run((outer_start.end.point, outer_end.start.point)),
        Run(outer_end.sample(4), SLIP_RADIUS),
    )
    return start_x, approach, exit_runs, Run(diagonal.sample(6)), outside


def slip_throat(templates: dict[int, Template]) -> Plan:
    """Four physical paths through one reserved slip and a three-road platform fan."""
    slip_geometry()
    start, upper_lead, upper_exit, falling, upper_slip = _legs(1)
    lower_start, lower_lead, lower_exit, rising, lower_slip = _legs(-1)
    if not isclose(start, lower_start, abs_tol=1e-8):
        raise ValueError("The reflected double slip approach stations disagree")

    upper_y, lower_y, third_y = 120.0, 60.0, 210.0
    exit_x = 2 * SLIP_CENTRE.x - start
    fan = Point(1465, upper_y)
    fan_clear, fan_branch = parallel_return(templates[7], fan, third_y, 680)
    if fan.x - exit_x < 40:
        raise ValueError("The fan turnout lies too close to the double slip exit arcs")
    platform_start = fan_clear.x + 18
    p1_stop, p2_stop, p3_stop = 2990.0, 3005.0, 3000.0
    plan = Plan(
        name="Minories with an outside double slip",
        subtitle="Four paths through one reserved formation and a three-platform fan",
        length=3020.0,
        depth=280.0,
        scenic_radius=6500.0,
        datum_y=third_y,
        runs=(
            horizontal(0, start, upper_y),
            horizontal(0, start, lower_y),
            *upper_lead,
            *lower_lead,
            falling,
            rising,
            *upper_slip,
            *lower_slip,
            *upper_exit,
            *lower_exit,
            horizontal(exit_x, p1_stop, lower_y),
            horizontal(exit_x, p2_stop, upper_y),
            *fan_branch,
            horizontal(fan_clear.x, p3_stop, third_y),
        ),
        switches=(Switch("DS", "DS 1:6", SLIP_CENTRE), Switch("T", 7, fan)),
        roads=(
            Road("P1", lower_y, platform_start, p1_stop, 740),
            Road("P2", upper_y, platform_start, p2_stop, 740),
            Road("P3", third_y, platform_start, p3_stop, 740),
        ),
        stages=(Stage("A", upper_y, 760), Stage("D", lower_y, 760)),
        strips=(
            Strip("P1 side platform", platform_start + 10, p1_stop, 12, 36),
            Strip("P2 and P3 island platform", platform_start + 10, p3_stop, 144, 186),
        ),
    )
    plan.verify()
    return plan
