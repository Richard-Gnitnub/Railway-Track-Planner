"""Nominal passing and platform checks for the Futers planning studies."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot, sqrt

from futers_curve_geometry import Plan

from railway_track_planner.geometry import Point

TEST_BODY_LENGTH = 260.0
TEST_BODY_WIDTH = 37.0
TEST_PIVOT_CENTRES = 186.0
PASSING_ALLOWANCE = 6.0
PLATFORM_ALLOWANCE = 3.0
REFERENCE_CENTRES = 44.67


@dataclass(frozen=True)
class TrackGap:
    name: str
    station: float
    low_y: float
    high_y: float

    def centre_spacing(self, plan: Plan) -> float:
        first = plan.project(Point(self.station, self.low_y))
        second = plan.project(Point(self.station, self.high_y))
        return first.distance_to(second)

    def body_gap(self, plan: Plan) -> float:
        for y in (self.low_y, self.high_y):
            on_road = any(
                run.points[0].y == y
                and run.points[-1].y == y
                and all(point.y == y for point in run.points)
                and min(run.points[0].x, run.points[-1].x)
                <= self.station
                <= max(run.points[0].x, run.points[-1].x)
                for run in plan.runs
            )
            if not on_road:
                raise ValueError(f"{plan.name}: {self.name} dimension lies outside a parallel road")
        return passing_gap(radius_at(plan, self.high_y), self.centre_spacing(plan))


@dataclass(frozen=True)
class PlatformEdge:
    name: str
    road_y: float
    edge_y: float

    def setback(self) -> float:
        return abs(self.road_y - self.edge_y)

    def clearance(self, plan: Plan) -> float:
        road = radius_at(plan, self.road_y)
        edge = radius_at(plan, self.edge_y)
        inside, outside = body_envelope(road)
        return edge - outside if edge > road else inside - edge


@dataclass(frozen=True)
class StageStrip:
    name: str
    centreline: tuple[Point, Point]
    outline: tuple[Point, ...]
    at_exit: bool = False


@dataclass(frozen=True)
class Extent:
    left: float
    right: float
    low: float
    high: float

    @property
    def width(self) -> float:
        return self.right - self.left

    @property
    def depth(self) -> float:
        return self.high - self.low


def radius_at(plan: Plan, y: float) -> float:
    return plan.scenic_radius + plan.datum_y - y


def body_envelope(radius: float) -> tuple[float, float]:
    """Radial extrema of a rigid rectangle on two pivots on a circular track."""
    chord = sqrt(radius**2 - (TEST_PIVOT_CENTRES / 2) ** 2)
    half_width = TEST_BODY_WIDTH / 2
    return chord - half_width, hypot(chord + half_width, TEST_BODY_LENGTH / 2)


def passing_gap(inner_radius: float, spacing: float) -> float:
    """Worst body-to-body gap allowing independent longitudinal positions."""
    _, inner_outside = body_envelope(inner_radius)
    outer_inside, _ = body_envelope(inner_radius + spacing)
    return outer_inside - inner_outside


def stage_strips(plan: Plan, half_width: float = 25.0) -> tuple[StageStrip, ...]:
    strips = []
    for stage in plan.stages:
        first, last = plan.stage_endpoints(stage)
        length = first.distance_to(last)
        normal = Point(
            (first.y - last.y) * half_width / length,
            (last.x - first.x) * half_width / length,
        )
        corners = tuple(
            Point(origin.x + sense * normal.x, origin.y + sense * normal.y)
            for origin, sense in ((first, 1), (last, 1), (last, -1), (first, -1))
        )
        strips.append(StageStrip(stage.name, (first, last), corners, stage.at_exit))
    return tuple(strips)


def full_extent(
    plan: Plan, staging: tuple[StageStrip, ...], extra_outline: tuple[Point, ...] = ()
) -> Extent:
    scene_width, scene_depth = plan.board_extents()
    boundary = tuple(point for strip in staging for point in strip.outline) + extra_outline
    extent = Extent(
        min((-scene_width / 2, *(point.x for point in boundary))),
        max((scene_width / 2, *(point.x for point in boundary))),
        min((0.0, *(point.y for point in boundary))),
        max((scene_depth, *(point.y for point in boundary))),
    )
    if extent.depth > 600:
        raise ValueError(f"{plan.name}: scene and staging exceed 600 mm")
    return extent
