"""Parametric track centrelines in millimetres, with +x right and +y up.

Headings are measured counter-clockwise in radians from +x. Distance along a
curve is measured from its start. Positive curvature turns left in that
direction, and negative curvature turns right.
"""

import math
from abc import ABC, abstractmethod
from bisect import bisect_right
from collections.abc import Mapping
from dataclasses import dataclass, field
from itertools import pairwise
from typing import ClassVar

# Positive nodes and weights for eight-point Gauss-Legendre integration.
# The symmetric nodes are used in pairs on each panel.
_GAUSS_NODES = (
    (0.1834346424956498, 0.3626837833783620),
    (0.5255324099163290, 0.3137066458778873),
    (0.7966664774136267, 0.2223810344533745),
    (0.9602898564975363, 0.1012285362903763),
)


def _finite(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    try:
        result = float(value)
    except OverflowError:
        raise ValueError(f"{name} must be a finite number") from None
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return 0.0 if result == 0.0 else result


def _positive(value: object, name: str) -> float:
    result = _finite(value, name)
    if result <= 0.0:
        raise ValueError(f"{name} must be positive")
    return result


def angle_delta(actual: float, expected: float) -> float:
    """Return the shortest signed difference between two headings, in radians."""
    return math.remainder(actual - expected, math.tau)


@dataclass(frozen=True)
class Point:
    """An XY position in model millimetres."""

    x: float
    y: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "x", _finite(self.x, "x"))
        object.__setattr__(self, "y", _finite(self.y, "y"))

    def distance_to(self, other: "Point") -> float:
        """Return straight-line distance to another point."""
        return math.hypot(self.x - other.x, self.y - other.y)

    def as_dict(self) -> dict[str, float]:
        """Return the canonical point fields."""
        return {"x": self.x, "y": self.y}


@dataclass(frozen=True)
class Pose:
    """A position and tangent heading."""

    point: Point
    heading: float

    def __post_init__(self) -> None:
        if not isinstance(self.point, Point):
            raise ValueError("pose point must be a Point")
        object.__setattr__(self, "heading", _finite(self.heading, "heading"))

    @property
    def x(self) -> float:
        return self.point.x

    @property
    def y(self) -> float:
        return self.point.y

    def as_dict(self) -> dict[str, float]:
        """Return the canonical pose fields."""
        return {**self.point.as_dict(), "heading": self.heading}


@dataclass(frozen=True)
class Curve(ABC):
    """A centreline parameterized by distance along the track."""

    start: Pose
    length: float
    kind: ClassVar[str]
    has_analytic_curvature: ClassVar[bool] = True

    def __post_init__(self) -> None:
        if not isinstance(self.start, Pose):
            raise ValueError("curve start must be a Pose")
        object.__setattr__(self, "length", _positive(self.length, "length"))

    def _station(self, distance: float) -> float:
        station = _finite(distance, "distance")
        if not 0.0 <= station <= self.length:
            raise ValueError("distance must be within the curve")
        return station

    @property
    def end(self) -> Pose:
        """Return the end position and tangent."""
        return self.pose_at(self.length)

    @abstractmethod
    def pose_at(self, s: float) -> Pose:
        """Return position and tangent at distance s."""

    @abstractmethod
    def curvature_at(self, s: float) -> float:
        """Return the signed curvature in inverse model millimetres."""

    def sample(self, max_step: float = 5.0) -> tuple[Point, ...]:
        """Sample equal distances along the curve, including both ends."""
        step = _positive(max_step, "max_step")
        count = max(1, math.ceil(self.length / step))
        return tuple(
            self.pose_at(self.length * (index / count)).point for index in range(count + 1)
        )

    def bounds(self) -> tuple[float, float, float, float]:
        """Return minimum x, minimum y, maximum x and maximum y."""
        start = self.start
        end = self.end
        return min(start.x, end.x), min(start.y, end.y), max(start.x, end.x), max(start.y, end.y)

    def _turning_bounds(self, intervals: tuple[float, ...]) -> tuple[float, float, float, float]:
        """Find all coordinate extrema on intervals of monotone heading."""
        quarter_turn = math.pi / 2.0
        points = [self.pose_at(s).point for s in intervals]
        for start, end in pairwise(intervals):
            start_heading = self._heading_at(start)
            end_heading = self._heading_at(end)
            minimum, maximum = sorted((start_heading, end_heading))
            for axis in range(
                math.ceil(minimum / quarter_turn), math.floor(maximum / quarter_turn) + 1
            ):
                heading = axis * quarter_turn
                if minimum < heading < maximum:
                    station = self._station_at_heading(
                        start, end, heading, start_heading < end_heading
                    )
                    points.append(self.pose_at(station).point)
        return (
            min(point.x for point in points),
            min(point.y for point in points),
            max(point.x for point in points),
            max(point.y for point in points),
        )

    def _heading_at(self, s: float) -> float:
        return self.pose_at(s).heading

    def _station_at_heading(self, lo: float, hi: float, heading: float, increasing: bool) -> float:
        for _ in range(54):
            middle = lo + (hi - lo) / 2.0
            if (self._heading_at(middle) < heading) == increasing:
                lo = middle
            else:
                hi = middle
        return lo + (hi - lo) / 2.0

    def as_dict(self) -> dict[str, object]:
        """Return the canonical curve fields."""
        return {"kind": self.kind, "start": self.start.as_dict(), "length": self.length}


def _circular_pose(start: Pose, s: float, curvature: float) -> Pose:
    """Evaluate a line or circular arc through its chord and chord bearing."""
    half_turn = 0.5 * (s * curvature)
    chord = s if half_turn == 0.0 else s * (math.sin(half_turn) / half_turn)
    bearing = start.heading + half_turn
    return Pose(
        Point(start.x + chord * math.cos(bearing), start.y + chord * math.sin(bearing)),
        start.heading + 2.0 * half_turn,
    )


@dataclass(frozen=True)
class Line(Curve):
    """A straight centreline."""

    kind: ClassVar[str] = "line"

    def pose_at(self, s: float) -> Pose:
        return _circular_pose(self.start, self._station(s), 0.0)

    def curvature_at(self, s: float) -> float:
        self._station(s)
        return 0.0


@dataclass(frozen=True)
class Arc(Curve):
    """A constant-curvature centreline, including the straight limit."""

    signed_curvature: float
    kind: ClassVar[str] = "arc"

    def __post_init__(self) -> None:
        super().__post_init__()
        curvature = _finite(self.signed_curvature, "signed_curvature")
        _finite(curvature * self.length, "heading change")
        object.__setattr__(self, "signed_curvature", curvature)

    def pose_at(self, s: float) -> Pose:
        return _circular_pose(self.start, self._station(s), self.signed_curvature)

    def curvature_at(self, s: float) -> float:
        self._station(s)
        return self.signed_curvature

    def _heading_at(self, s: float) -> float:
        return self.start.heading + s * self.signed_curvature

    def bounds(self) -> tuple[float, float, float, float]:
        if abs(self.signed_curvature) * self.length >= math.tau:
            radius = 1.0 / abs(self.signed_curvature)
            signed_radius = 1.0 / self.signed_curvature
            centre_x = self.start.x - signed_radius * math.sin(self.start.heading)
            centre_y = self.start.y + signed_radius * math.cos(self.start.heading)
            return centre_x - radius, centre_y - radius, centre_x + radius, centre_y + radius
        return self._turning_bounds((0.0, self.length))

    def as_dict(self) -> dict[str, object]:
        return {**super().as_dict(), "signed_curvature": self.signed_curvature}


@dataclass(frozen=True)
class Transition(Curve):
    """A clothoid whose curvature varies linearly with distance."""

    start_curvature: float
    end_curvature: float
    kind: ClassVar[str] = "transition"

    def __post_init__(self) -> None:
        super().__post_init__()
        start = _finite(self.start_curvature, "start_curvature")
        end = _finite(self.end_curvature, "end_curvature")
        _finite(max(abs(start), abs(end)) * self.length, "curvature-distance product")
        object.__setattr__(self, "start_curvature", start)
        object.__setattr__(self, "end_curvature", end)

    def _curvature_at(self, s: float) -> float:
        share = s / self.length
        return (1.0 - share) * self.start_curvature + share * self.end_curvature

    def curvature_at(self, s: float) -> float:
        return self._curvature_at(self._station(s))

    def _heading_at(self, s: float) -> float:
        mean_curvature = self.start_curvature * 0.5 + self._curvature_at(s) * 0.5
        return self.start.heading + s * mean_curvature

    def pose_at(self, s: float) -> Pose:
        station = self._station(s)
        if station == 0.0:
            return self.start
        if self.start_curvature == self.end_curvature:
            return _circular_pose(self.start, station, self.start_curvature)

        curvature = max(abs(self.start_curvature), abs(self._curvature_at(station)))
        panels = max(1, math.ceil(station * curvature / (math.pi / 2.0)))
        width = station / panels
        half_width = width / 2.0
        x_terms = []
        y_terms = []
        for panel in range(panels):
            centre = width * (panel + 0.5)
            for node, weight in _GAUSS_NODES:
                offset = half_width * node
                lower = self._heading_at(centre - offset)
                upper = self._heading_at(centre + offset)
                x_terms.append(weight * (math.cos(lower) + math.cos(upper)))
                y_terms.append(weight * (math.sin(lower) + math.sin(upper)))
        return Pose(
            Point(
                self.start.x + half_width * math.fsum(x_terms),
                self.start.y + half_width * math.fsum(y_terms),
            ),
            self._heading_at(station),
        )

    def bounds(self) -> tuple[float, float, float, float]:
        if self.start_curvature == self.end_curvature:
            return Arc(self.start, self.length, self.start_curvature).bounds()
        if (
            min(self.start_curvature, self.end_curvature)
            < 0.0
            < max(
                self.start_curvature,
                self.end_curvature,
            )
        ):
            start, end = abs(self.start_curvature), abs(self.end_curvature)
            ratio = start / end if start < end else end / start
            share = ratio / (1.0 + ratio) if start < end else 1.0 / (1.0 + ratio)
            return self._turning_bounds((0.0, self.length * share, self.length))
        return self._turning_bounds((0.0, self.length))

    def as_dict(self) -> dict[str, object]:
        return {
            **super().as_dict(),
            "start_curvature": self.start_curvature,
            "end_curvature": self.end_curvature,
        }


@dataclass(frozen=True, init=False)
class Polyline(Curve):
    """Imported ordered vertices with an explicitly unknown smooth centreline."""

    points: tuple[Point, ...]
    _stations: tuple[float, ...] = field(repr=False)
    _headings: tuple[float, ...] = field(repr=False)
    kind: ClassVar[str] = "polyline"
    has_analytic_curvature: ClassVar[bool] = False

    def __init__(self, points: tuple[Point, ...]) -> None:
        vertices = tuple(points)
        if len(vertices) < 2 or not all(isinstance(point, Point) for point in vertices):
            raise ValueError("polyline requires at least two points")
        stations = [0.0]
        headings = []
        for start, end in pairwise(vertices):
            length = _positive(start.distance_to(end), "polyline segment length")
            station = _finite(stations[-1] + length, "polyline length")
            if station == stations[-1]:
                raise ValueError("polyline segment is too short to distinguish in chainage")
            stations.append(station)
            headings.append(math.atan2(end.y - start.y, end.x - start.x))
        object.__setattr__(self, "points", vertices)
        object.__setattr__(self, "_stations", tuple(stations))
        object.__setattr__(self, "_headings", tuple(headings))
        super().__init__(Pose(vertices[0], headings[0]), stations[-1])

    def pose_at(self, s: float) -> Pose:
        station = self._station(s)
        if station == self.length:
            return Pose(self.points[-1], self._headings[-1])
        index = bisect_right(self._stations, station) - 1
        a, b = self.points[index : index + 2]
        start, end = self._stations[index : index + 2]
        fraction = (station - start) / (end - start)
        point = Point(a.x + fraction * (b.x - a.x), a.y + fraction * (b.y - a.y))
        return Pose(point, self._headings[index])

    def curvature_at(self, s: float) -> float:
        self._station(s)
        raise ValueError("analytic curvature is unavailable for a sampled centreline")

    def sampled_curvatures(self) -> tuple[float, ...]:
        """Estimate turn per unit distance at each interior source vertex."""
        return tuple(
            angle_delta(after, before) / ((self._stations[index + 2] - self._stations[index]) / 2.0)
            for index, (before, after) in enumerate(pairwise(self._headings))
        )

    def sample(self, max_step: float = 5.0) -> tuple[Point, ...]:
        """Keep every source vertex and subdivide edges longer than max_step."""
        step = _positive(max_step, "max_step")
        samples = []
        for start, end in pairwise(self.points):
            count = math.ceil(start.distance_to(end) / step)
            samples.append(start)
            samples.extend(
                Point(
                    start.x + (end.x - start.x) * (index / count),
                    start.y + (end.y - start.y) * (index / count),
                )
                for index in range(1, count)
            )
        return (*samples, self.points[-1])

    def bounds(self) -> tuple[float, float, float, float]:
        return (
            min(point.x for point in self.points),
            min(point.y for point in self.points),
            max(point.x for point in self.points),
            max(point.y for point in self.points),
        )

    def as_dict(self) -> dict[str, object]:
        return {"kind": self.kind, "points": [point.as_dict() for point in self.points]}


def numerical_curvature(curve: Curve, s: float, step: float = 1.0) -> float:
    """Estimate signed curvature from positions on a smooth centreline.

    A centred stencil applies in the interior. Boundary stations use a
    one-sided stencil so the position samples stay on the curve. The estimate
    uses no analytic tangents or curvature values. For an imported polyline,
    use its sampled curvatures as diagnostics instead.
    """
    if not curve.has_analytic_curvature:
        raise ValueError("numerical curvature requires a smooth centreline")
    s = curve._station(s)
    interval = min(_positive(step, "step"), curve.length / 5.0)
    if 2.0 * interval <= s <= curve.length - 2.0 * interval:
        offsets = (-2, -1, 0, 1, 2)
        first = (1, -8, 0, 8, -1)
        second = (-1, 16, -30, 16, -1)
    else:
        offsets = (0, 1, 2, 3, 4, 5)
        first = (-25, 48, -36, 16, -3, 0)
        second = (45, -154, 214, -156, 61, -10)
        interval = (
            min(interval, (curve.length - s) / 5.0)
            if s < curve.length / 2.0
            else -min(interval, s / 5.0)
        )
    if interval == 0.0:
        raise ValueError("curve is too short for numerical curvature")

    reference = curve.pose_at(s).point
    positions = tuple(
        curve.pose_at(max(0.0, min(curve.length, s + offset * interval))).point
        for offset in offsets
    )
    x = [(point.x - reference.x) / interval for point in positions]
    y = [(point.y - reference.y) / interval for point in positions]
    dx = math.fsum(weight * value for weight, value in zip(first, x)) / 12.0
    dy = math.fsum(weight * value for weight, value in zip(first, y)) / 12.0
    ddx = math.fsum(weight * value for weight, value in zip(second, x)) / (12.0 * interval)
    ddy = math.fsum(weight * value for weight, value in zip(second, y)) / (12.0 * interval)
    speed = math.hypot(dx, dy)
    if speed == 0.0:
        raise ValueError("numerical curvature requires distinct sample positions")
    return (dx * ddy - dy * ddx) / speed**3


def _require_fields(record: Mapping[str, object], names: set[str], name: str) -> None:
    if set(record) != names:
        raise ValueError(f"{name} must contain exactly {', '.join(sorted(names))}")


def parse_pose(record: object) -> Pose:
    """Read a canonical pose record."""
    if not isinstance(record, Mapping):
        raise ValueError("pose must be an object")
    _require_fields(record, {"x", "y", "heading"}, "pose")
    point = Point(_finite(record["x"], "x"), _finite(record["y"], "y"))
    return Pose(point, _finite(record["heading"], "heading"))


def parse_point(record: object) -> Point:
    """Read a canonical point record."""
    if not isinstance(record, Mapping):
        raise ValueError("point must be an object")
    _require_fields(record, {"x", "y"}, "point")
    return Point(_finite(record["x"], "x"), _finite(record["y"], "y"))


def parse_curve(record: object) -> Curve:
    """Read a parametric centreline or explicitly sampled centreline."""
    if not isinstance(record, Mapping):
        raise ValueError("curve must be an object")
    kind = record.get("kind")
    common = {"kind", "start", "length"}
    if kind == "line":
        _require_fields(record, common, "line")
        return Line(parse_pose(record["start"]), _finite(record["length"], "length"))
    if kind == "arc":
        _require_fields(record, common | {"signed_curvature"}, "arc")
        return Arc(
            parse_pose(record["start"]),
            _finite(record["length"], "length"),
            _finite(record["signed_curvature"], "signed_curvature"),
        )
    if kind == "transition":
        _require_fields(record, common | {"start_curvature", "end_curvature"}, "transition")
        return Transition(
            parse_pose(record["start"]),
            _finite(record["length"], "length"),
            _finite(record["start_curvature"], "start_curvature"),
            _finite(record["end_curvature"], "end_curvature"),
        )
    if kind == "polyline":
        _require_fields(record, {"kind", "points"}, "polyline")
        if not isinstance(record["points"], list):
            raise ValueError("polyline points must be an array")
        return Polyline(tuple(parse_point(point) for point in record["points"]))
    raise ValueError(f"unsupported curve kind {kind!r}")
