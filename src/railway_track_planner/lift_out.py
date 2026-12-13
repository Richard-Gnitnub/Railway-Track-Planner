"""Evaluate Maryport's removable lift-out and door sweep without editing the layout."""

from dataclasses import dataclass
from itertools import accumulate, pairwise

from .geometry import Point, Polyline
from .model import Feature, Layout
from .sampled import source_points
from .validation import Finding, _boxes_overlap, _inside, _point_to_segment, _proper_crossing

FITTED = "fitted"
REMOVED = "removed"
STATES = (FITTED, REMOVED)

_TRACKS = (("DOWN.route", "outer", "down_insert"), ("UP.route", "inner", "up_insert"))
_DOOR_ID = "NE-DOOR-SWING"
_DECK_ID = "NE-LIFT-OUT"
_SOURCE_TOLERANCE_MM = 1e-7


@dataclass(frozen=True)
class LiftOutSpan:
    """Removable track between source bridge cuts, measured on the accepted route."""

    route: str
    start_mm: float
    end_mm: float

    def as_dict(self) -> dict[str, float | str]:
        return {"route": self.route, "start_mm": self.start_mm, "end_mm": self.end_mm}


def _fraction_on_segment(point: Point, start: Point, end: Point, label: str) -> float:
    dx, dy = end.x - start.x, end.y - start.y
    length = start.distance_to(end)
    if length == 0:
        raise ValueError(f"{label}: source cut has a degenerate segment")
    fraction = ((point.x - start.x) * dx + (point.y - start.y) * dy) / length**2
    projected = Point(start.x + fraction * dx, start.y + fraction * dy)
    if not 0 <= fraction <= 1 or projected.distance_to(point) > _SOURCE_TOLERANCE_MM:
        raise ValueError(f"{label}: source cut does not lie on the expected segment")
    return fraction


def _verified_spans(
    layout: Layout,
    source: dict,
) -> tuple[tuple[LiftOutSpan, tuple[Point, ...]], ...]:
    tracks = {route.id: route.curves for element in layout.elements for route in element.routes}
    lift_out = source["ne_lift_out"]
    cuts = {side: source_points(lift_out[f"{side}_cut"]) for side in ("west", "east")}
    result = []
    for route, source_track, source_insert in _TRACKS:
        curves = tracks.get(route, ())
        full = source_points(source[source_track])
        insert = source_points(lift_out[source_insert])
        fixed_paths = source["fixed_tracks"][source_track]
        if len(fixed_paths) != 1:
            raise ValueError(f"{route}: expected one source fixed track path")
        fixed = source_points(fixed_paths[0])
        if (
            len(curves) != 1
            or not isinstance(curves[0], Polyline)
            or curves[0].points != full
            or full[0] != full[-1]
        ):
            raise ValueError(f"{route}: accepted route differs from its closed source trace")
        if len(insert) < 3 or len(fixed) < 3 or (fixed[0], fixed[-1]) != (insert[-1], insert[0]):
            raise ValueError(f"{route}: the source insert and fixed path have different cut points")
        first = full.index(insert[1]) if insert[1] in full else 0
        after = first + len(insert) - 2
        if (
            first == 0
            or after >= len(full)
            or full[first:after] != insert[1:-1]
            or full[after:] + full[1:first] != fixed[1:-1]
        ):
            raise ValueError(
                f"{route}: source insert and fixed vertices do not partition the route"
            )
        stations = tuple(accumulate((a.distance_to(b) for a, b in pairwise(full)), initial=0.0))
        boundaries = []
        for side, point, index in (("west", insert[0], first), ("east", insert[-1], after)):
            cut = cuts[side]
            if len(cut) != 2:
                raise ValueError(f"{route}: {side} cut needs two endpoints")
            label = f"{route} {side}"
            _fraction_on_segment(point, *cut, label)
            fraction = _fraction_on_segment(point, full[index - 1], full[index], label)
            boundaries.append(
                stations[index - 1] + fraction * (stations[index] - stations[index - 1])
            )
        start, end = boundaries
        if not 0 < start < end < stations[-1]:
            raise ValueError(f"{route}: source cuts do not form an increasing interior span")
        result.append((LiftOutSpan(route, start, end), fixed))
    return tuple(result)


def lift_out_spans(layout: Layout, source: dict) -> tuple[LiftOutSpan, ...]:
    """Recover both cuts without inserting or removing accepted route vertices."""
    return tuple(span for span, _ in _verified_spans(layout, source))


def _edge_contacts(a: Point, b: Point, c: Point, d: Point) -> bool:
    if not _boxes_overlap(a, b, c, d, _SOURCE_TOLERANCE_MM):
        return False
    return (
        _proper_crossing(a, b, c, d)
        or min(
            _point_to_segment(a, c, d),
            _point_to_segment(b, c, d),
            _point_to_segment(c, a, b),
            _point_to_segment(d, a, b),
        )
        <= _SOURCE_TOLERANCE_MM
    )


def _footprint_contacts(
    points: tuple[Point, ...],
    sweep: tuple[Point, ...],
    *,
    board: bool = False,
) -> bool:
    if not points:
        return False
    left = Point(min(point.x for point in sweep), min(point.y for point in sweep))
    right = Point(max(point.x for point in sweep), max(point.y for point in sweep))
    if any(
        left.x <= p.x <= right.x and left.y <= p.y <= right.y and _inside(p, sweep) for p in points
    ):
        return True
    if board and _inside(sweep[0], points):
        return True
    footprint = (*points, points[0]) if board and points[0] != points[-1] else points
    sweep_edges = tuple(pairwise((*sweep, sweep[0])))
    return any(
        _edge_contacts(a, b, c, d)
        for a, b in pairwise(footprint)
        if _boxes_overlap(a, b, left, right, _SOURCE_TOLERANCE_MM)
        for c, d in sweep_edges
    )


def _required_feature(features: dict[str, Feature], identity: str, kind: str) -> Feature:
    feature = features.get(identity)
    if feature is None or feature.kind != kind or len(feature.points) < 3:
        raise ValueError(f"{identity}: expected a {kind} polygon")
    return feature


def door_findings(
    layout: Layout, source: dict, state: str, *, door_open: bool
) -> tuple[Finding, ...]:
    """Check an open sweep against the fitted or retained physical geometry."""
    if state not in STATES:
        raise ValueError(f"unknown lift-out state {state!r}; expected fitted or removed")
    if type(door_open) is not bool:
        raise ValueError("door_open must be a boolean")
    if not door_open:
        return ()

    fixed = {span.route: path for span, path in _verified_spans(layout, source)}
    features = {feature.id: feature for feature in layout.features}
    sweep = _required_feature(features, _DOOR_ID, "obstacle").points
    deck = _required_feature(features, _DECK_ID, "baseboard")
    _required_feature(features, "FIXED-BOARD", "baseboard")
    if sweep != source_points(source["ne_lift_out"]["door_swing"]) or deck.points != source_points(
        source["ne_lift_out"]["deck"]
    ):
        raise ValueError("door sweep or lift-out deck differs from the verified source")

    conflicts = []
    for element in layout.elements:
        for route in element.routes:
            if state == REMOVED and route.id in fixed:
                branches = (fixed[route.id],)
            else:
                branches = tuple(
                    curve.points
                    if isinstance(curve, Polyline)
                    else curve.sample(layout.rules.sample_step_mm)
                    for curve in route.curves
                )
            if any(_footprint_contacts(points, sweep) for points in branches):
                conflicts.append(route.id)
    for feature in layout.features:
        # The fascia is a planning outline. The two physical board footprints
        # are the fixed board and the removable deck.
        if (
            feature.kind == "baseboard"
            and feature.id != "FASCIA"
            and (state == FITTED or feature.id != _DECK_ID)
            and _footprint_contacts(feature.points, sweep, board=True)
        ):
            conflicts.append(feature.id)
    return tuple(
        Finding("CLR-002", identity, f"conflicts with {_DOOR_ID}") for identity in sorted(conflicts)
    )
