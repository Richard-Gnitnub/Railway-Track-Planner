"""Centre-lines and dimensions for the curved Futers studies."""

from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, inf, radians, sin

from futers_worked import Template

from railway_track_planner.geometry import Point, Pose

MAX_SOURCE_HEADING = radians(15)


@dataclass(frozen=True)
class Run:
    points: tuple[Point, ...]
    minimum_radius: float = inf


@dataclass(frozen=True)
class Switch:
    id: str
    number: int | str
    at: Point


@dataclass(frozen=True)
class Road:
    name: str
    y: float
    start: float
    stop: float
    required: float


@dataclass(frozen=True)
class Stage:
    name: str
    y: float
    length: float
    at_exit: bool = False


@dataclass(frozen=True)
class Strip:
    name: str
    x0: float
    x1: float
    y0: float
    y1: float


@dataclass(frozen=True)
class Plan:
    name: str
    subtitle: str
    length: float
    depth: float
    scenic_radius: float
    datum_y: float
    runs: tuple[Run, ...]
    switches: tuple[Switch, ...]
    roads: tuple[Road, ...]
    stages: tuple[Stage, ...]
    strips: tuple[Strip, ...]

    def project(self, point: Point) -> Point:
        angle = (point.x - self.length / 2) / self.scenic_radius
        radius = self.scenic_radius + self.datum_y - point.y
        return Point(radius * sin(angle), self.scenic_radius + self.datum_y - radius * cos(angle))

    def scale_at(self, y: float) -> float:
        return 1 + (self.datum_y - y) / self.scenic_radius

    def standing_length(self, road: Road) -> float:
        return abs(road.stop - road.start) * self.scale_at(road.y)

    def board_extents(self) -> tuple[float, float]:
        angle = self.length / (2 * self.scenic_radius)
        outside = self.scenic_radius + self.datum_y
        return 2 * outside * sin(angle), outside - (outside - self.depth) * cos(angle)

    def stage_endpoints(self, stage: Stage) -> tuple[Point, Point]:
        if stage.at_exit:
            mouth = self.project(Point(self.length, stage.y))
            heading = self.length / (2 * self.scenic_radius)
            return (
                Point(mouth.x + stage.length * cos(heading), mouth.y + stage.length * sin(heading)),
                mouth,
            )
        mouth = self.project(Point(0, stage.y))
        heading = -self.length / (2 * self.scenic_radius)
        return (
            Point(mouth.x - stage.length * cos(heading), mouth.y - stage.length * sin(heading)),
            mouth,
        )

    def overall_depth(self) -> float:
        _, depth = self.board_extents()
        low, high = 0.0, depth
        for stage in self.stages:
            first, second = self.stage_endpoints(stage)
            low = min(low, first.y, second.y)
            high = max(high, first.y, second.y)
        return high - low

    def minimum_radius_bound(self) -> float:
        # All routes sit on or outside the datum. The polar transformation
        # scales their source curvature by at most one at these headings.
        source = min(run.minimum_radius for run in self.runs)
        extra = (1 + sin(MAX_SOURCE_HEADING) ** 2) / self.scenic_radius
        return 1 / (1 / source + extra)

    def verify(self) -> None:
        _, board_depth = self.board_extents()
        if board_depth > 600 or self.overall_depth() > 600:
            raise ValueError(f"{self.name} exceeds the 600 mm overall depth")
        for run in self.runs:
            for point in run.points:
                if not (0 <= point.x <= self.length and 0 <= point.y <= self.datum_y + 1e-6):
                    raise ValueError(
                        f"{self.name} contains a rail outside the checked radial strip"
                    )
            for first, last in zip(run.points, run.points[1:]):
                if abs(atan2(last.y - first.y, abs(last.x - first.x))) > MAX_SOURCE_HEADING:
                    raise ValueError(f"{self.name} exceeds the source heading bound")
        if self.minimum_radius_bound() < 500:
            raise ValueError(f"{self.name} fails the running radius requirement")
        for road in self.roads:
            if self.standing_length(road) < road.required:
                raise ValueError(f"{self.name} has a short standing length at {road.name}")


def horizontal(start: float, stop: float, y: float) -> Run:
    return Run((Point(start, y), Point(stop, y)))


def branch(template: Template, toe: Pose, hand: int = 1) -> Run:
    c, s = cos(toe.heading), sin(toe.heading)
    return Run(
        tuple(
            Point(
                toe.x + point.x * c - hand * point.y * s,
                toe.y + point.x * s + hand * point.y * c,
            )
            for point in template.branch
        ),
        template.minimum_radius,
    )
