"""Nominal 00-BF Minories throat, directions and geometry checks."""

from __future__ import annotations

import json
from dataclasses import dataclass
from itertools import groupby
from math import hypot, radians, sin

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, horizontal
from futers_worked import Template
from futers_yard import parallel_return, regular_crossover
from illustrations import ASSETS

from railway_track_planner.geometry import Point

DEPARTURE_Y = 60.0
ARRIVAL_Y = 120.0
THIRD_ROAD_Y = 210.0
SCENE_LENGTH = 3260.0
SCENE_RADIUS = 6500.0
SCENE_DEPTH = 280.0
STAGING_LENGTH = 760.0
STANDING_REQUIRED = 740.0
TERMINAL_RETURN_RADIUS = 680.0

# In increasing developed station. Native regular-vee switch and closure
# curves have the same sign on each leg.
FORWARD_SOURCE_SIGNS = {"XD": (1, -1), "XA": (-1, 1), "T": (1, -1)}


@dataclass(frozen=True)
class RouteCheck:
    movement: str
    via: tuple[str, ...]
    resources: tuple[str, ...]
    developed_signs: tuple[int, ...]
    rolled_signs: tuple[int, ...]

    @property
    def developed_changes(self) -> int:
        return len(self.developed_signs) - 1 if self.developed_signs else 0

    @property
    def rolled_changes(self) -> int:
        return len(self.rolled_signs) - 1


@dataclass(frozen=True)
class LinkCheck:
    name: str
    developed_splice_mm: float
    rolled_splice_mm: float
    developed_between_bends_mm: float
    rolled_between_bends_mm: float


@dataclass(frozen=True)
class _Link:
    name: str
    template: Template
    points: tuple[Point, Point]
    two_turnouts: bool


def _crossover(
    template: Template, first: Point, destination_y: float
) -> tuple[Point, tuple[Run, Run, Run]]:
    """Use one regular crossover construction for opposite handedness."""
    second, runs = regular_crossover(template, Point(first.x, 0), abs(destination_y - first.y))
    hand = 1 if destination_y > first.y else -1
    reflected = tuple(
        Run(
            tuple(Point(point.x, first.y + hand * point.y) for point in run.points),
            run.minimum_radius,
        )
        for run in runs
    )
    return Point(second.x, destination_y), reflected


def _model(templates: dict[int, Template], return_radius: float) -> tuple[Plan, tuple[_Link, ...]]:
    if STAGING_LENGTH < STANDING_REQUIRED:
        raise ValueError("Minories staging cannot hold the specified coupled train and allowance")

    b7 = templates[7]
    b8 = templates[8]
    xd_first = Point(120, DEPARTURE_Y)
    xa_first = Point(925, ARRIVAL_Y)
    t_toe = Point(1640, ARRIVAL_Y)
    xd_last, xd = _crossover(b8, xd_first, ARRIVAL_Y)
    xa_last, xa = _crossover(b8, xa_first, DEPARTURE_Y)
    parallel, branch = parallel_return(b7, t_toe, THIRD_ROAD_Y, return_radius)

    # Keep adjacent turnout leads clear in the developed frame. These are
    # registration positions for fitting, independent of vehicle fouling.
    if min(xa_first.x - xd_last.x, t_toe.x - xa_last.x) < 40:
        raise ValueError("Minories crossover leads leave too little plain track between toes")

    plan = Plan(
        "Minories-style terminus",
        "Two opposing crossovers and three platform roads",
        SCENE_LENGTH,
        SCENE_DEPTH,
        SCENE_RADIUS,
        THIRD_ROAD_Y,
        (
            horizontal(0, 3210, DEPARTURE_Y),
            horizontal(0, 3240, ARRIVAL_Y),
            *xd,
            *xa,
            *branch,
            horizontal(parallel.x, 3220, THIRD_ROAD_Y),
        ),
        (
            Switch("XD1", 8, xd_first),
            Switch("XD2", 8, xd_last),
            Switch("XA1", 8, xa_first),
            Switch("XA2", 8, xa_last),
            Switch("T", 7, t_toe),
        ),
        (
            Road("P1", DEPARTURE_Y, 2180, 3210, STANDING_REQUIRED),
            Road("P2", ARRIVAL_Y, parallel.x + 18, 3240, STANDING_REQUIRED),
            Road("P3", THIRD_ROAD_Y, parallel.x + 18, 3220, STANDING_REQUIRED),
        ),
        (Stage("A", ARRIVAL_Y, STAGING_LENGTH), Stage("D", DEPARTURE_Y, STAGING_LENGTH)),
        (
            Strip("P1 side platform", 2190, 3210, 12, 36),
            Strip("P2 and P3 island platform", parallel.x + 28, 3220, 144, 186),
        ),
    )
    links = (
        _Link("XD", b8, (xd[1].points[0], xd[1].points[-1]), True),
        _Link("XA", b8, (xa[1].points[0], xa[1].points[-1]), True),
        _Link("T", b7, (branch[1].points[0], branch[1].points[-1]), False),
    )
    return plan, links


def minories(
    templates: dict[int, Template], *, return_radius: float = TERMINAL_RETURN_RADIUS
) -> Plan:
    """Construct the candidate or substitute a return radius for comparison."""
    return _model(templates, return_radius)[0]


def _native_readback() -> dict[int, dict]:
    data = json.loads((ASSETS / "futers-b-turnouts.json").read_text(encoding="utf-8"))
    return {row["number"]: row for row in data["turnouts"]}


def _rolled_line_length(plan: Plan, first: Point, last: Point) -> float:
    """Simpson-integrate a straight link after rolling it onto the scenic arc."""
    dx, dy = last.x - first.x, last.y - first.y

    # The developed-line tangent and lateral projection remain explicit.
    def speed(step: float) -> float:
        return hypot(plan.scale_at(first.y + step * dy) * dx, dy)

    divisions = 128
    total = speed(0) + speed(1)
    total += 4 * sum(speed(n / divisions) for n in range(1, divisions, 2))
    total += 2 * sum(speed(n / divisions) for n in range(2, divisions, 2))
    return total / (3 * divisions)


def throat_links(templates: dict[int, Template]) -> tuple[LinkCheck, ...]:
    """Measure drawn join links and straight splice intervals between bends."""
    plan, links = _model(templates, TERMINAL_RETURN_RADIUS)
    native_data = _native_readback()
    results = []
    for link in links:
        first, last = link.points
        closure_x = native_data[link.template.number]["phase_x_mm"][-1]
        corner_dx = link.template.branch[-1].x - closure_x
        slope = (last.y - first.y) / (last.x - first.x)
        closure_first = Point(first.x - corner_dx, first.y - corner_dx * slope)
        closure_last = (
            Point(last.x + corner_dx, last.y + corner_dx * slope) if link.two_turnouts else last
        )
        results.append(
            LinkCheck(
                link.name,
                first.distance_to(last),
                _rolled_line_length(plan, first, last),
                closure_first.distance_to(closure_last),
                _rolled_line_length(plan, closure_first, closure_last),
            )
        )
    return tuple(results)


def _signs(formations: tuple[str, ...], *, rolled: bool, inbound: bool) -> tuple[int, ...]:
    # The transformed centreline of each developed tangent bends in the same
    # direction as the scenic datum. A nonzero developed bend retains its sign.
    nonzero = [1] if rolled else []
    for formation in formations:
        for sign in FORWARD_SOURCE_SIGNS[formation]:
            nonzero.append(sign)
            if rolled:
                nonzero.append(1)
    compressed = tuple(sign for sign, _ in groupby(nonzero))
    return compressed if inbound else tuple(-sign for sign in reversed(compressed))


def route_checks(templates: dict[int, Template]) -> tuple[RouteCheck, ...]:
    """Count sign changes between nonzero running bends on each directed route."""
    plan = minories(templates)
    plan.verify()
    native = _native_readback()
    gentlest_source_radius = max(
        TERMINAL_RETURN_RADIUS,
        *(native[number]["centreline_switch_radius_mm"] for number in (7, 8)),
        *(templates[number].minimum_radius for number in (7, 8)),
    )
    # The exact curvature numerator is a*k + scenic contribution, where
    # a is the radial scale and k the developed curvature. a >= 1 for all
    # running centrelines. Bound the positive contribution over the permitted
    # 15 degree developed heading range so negative source bends stay negative.
    scene_term = (plan.scale_at(0) ** 2 + 2 * sin(radians(15)) ** 2) / plan.scenic_radius
    if scene_term >= 1 / gentlest_source_radius:
        raise ValueError("Signed-curvature effects need individual review for this Minories roll")

    movements = (
        ("A to P1", ("XA",), ("XD2", "XA1", "XA2"), True),
        ("A to P2", (), ("XD2", "XA1", "T"), True),
        ("A to P3", ("T",), ("XD2", "XA1", "T"), True),
        ("P1 to D", (), ("XA2", "XD1"), False),
        ("P2 to D", ("XD",), ("T", "XA1", "XD2", "XD1"), False),
        ("P3 to D", ("XD", "T"), ("T", "XA1", "XD2", "XD1"), False),
    )
    return tuple(
        RouteCheck(
            name,
            formations if inbound else formations[::-1],
            resources,
            _signs(formations, rolled=False, inbound=inbound),
            _signs(formations, rolled=True, inbound=inbound),
        )
        for name, formations, resources, inbound in movements
    )
