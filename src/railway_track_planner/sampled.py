"""Planning records for fixed, ordered source vertices."""

from math import pi

from .geometry import Point, Polyline, Pose
from .model import Element, Feature, Port, TrackRoute


def source_points(rows: list[list[float]]) -> tuple[Point, ...]:
    return tuple(Point(*point) for point in rows)


def fixed_track(identity: str, kind: str, label: str, rows: list[list[float]]) -> Element:
    curve = Polyline(source_points(rows))
    start = Port(f"{identity}.start", Pose(curve.start.point, curve.start.heading + pi))
    end = Port(f"{identity}.end", curve.end)
    route = TrackRoute(f"{identity}.route", start.id, end.id, (curve,))
    return Element(identity, kind, label, False, (start, end), (route,))


def fixed_feature(identity: str, kind: str, label: str, rows: list[list[float]]) -> Feature:
    return Feature(identity, kind, label, False, source_points(rows))
