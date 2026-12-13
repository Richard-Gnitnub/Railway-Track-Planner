"""Independent validation of track geometry, relationships and operating paths."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import combinations, pairwise
from math import floor, pi

from .geometry import Arc, Curve, Line, Point, angle_delta, numerical_curvature
from .model import Layout, TrackRoute
from .operations import assess


@dataclass(frozen=True)
class Finding:
    rule: str
    subject: str
    detail: str
    severity: str = "mandatory"

    def as_dict(self) -> dict:
        return {
            "rule": self.rule,
            "subject": self.subject,
            "detail": self.detail,
            "severity": self.severity,
        }


@dataclass(frozen=True)
class JunctionContact:
    """A local, intended contact between two named centreline routes."""

    first: str
    second: str
    point: Point
    radius_mm: float

    def includes(self, point: Point) -> bool:
        return self.point.distance_to(point) <= self.radius_mm


def curvature_reverses(
    curves: tuple[tuple[Curve, bool], ...],
    tolerance: float,
    straight_mm: float,
) -> bool:
    """Ignore curvature noise and recognise straight relief between opposing curves."""
    previous = 0
    relief = 0.0
    for curve, forward in curves:
        if not curve.has_analytic_curvature:
            previous, relief = 0, 0.0
            continue
        increasing = (curve.curvature_at(0), curve.curvature_at(curve.length))
        values = increasing if forward else (-increasing[1], -increasing[0])
        signs = [1 if value > tolerance else -1 if value < -tolerance else 0 for value in values]
        significant = [sign for sign in signs if sign]
        if not significant:
            relief += curve.length
            continue
        if significant[0] != significant[-1]:
            return True
        sign = significant[0]
        if previous and sign != previous and (relief == 0 or relief < straight_mm):
            return True
        previous, relief = sign, 0.0
    return False


def _cross(a: Point, b: Point, c: Point) -> float:
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def _proper_crossing(a: Point, b: Point, c: Point, d: Point) -> bool:
    return _cross(a, b, c) * _cross(a, b, d) < 0 and _cross(c, d, a) * _cross(c, d, b) < 0


def _point_to_segment(point: Point, a: Point, b: Point) -> float:
    dx, dy = b.x - a.x, b.y - a.y
    squared = dx * dx + dy * dy
    if not squared:
        return point.distance_to(a)
    t = max(0.0, min(1.0, ((point.x - a.x) * dx + (point.y - a.y) * dy) / squared))
    return point.distance_to(Point(a.x + t * dx, a.y + t * dy))


def _inside(point: Point, polygon: tuple[Point, ...]) -> bool:
    closed = (*polygon, polygon[0])
    inside = False
    for a, b in pairwise(closed):
        if _point_to_segment(point, a, b) <= 1e-8:
            return True
        if (a.y > point.y) != (b.y > point.y):
            at_x = a.x + (point.y - a.y) * (b.x - a.x) / (b.y - a.y)
            if point.x < at_x:
                inside = not inside
    return inside


def _segments(route: TrackRoute, step_mm: float) -> tuple:
    return tuple((a, b) for curve in route.curves for a, b in pairwise(curve.sample(step_mm)))


def _boxes_overlap(a: Point, b: Point, c: Point, d: Point, margin: float = 0) -> bool:
    return (
        max(a.x, b.x) + margin >= min(c.x, d.x)
        and max(c.x, d.x) + margin >= min(a.x, b.x)
        and max(a.y, b.y) + margin >= min(c.y, d.y)
        and max(c.y, d.y) + margin >= min(a.y, b.y)
    )


def _cells(a: Point, b: Point, pitch: float, margin: float) -> Iterator[tuple[int, int]]:
    first_column = floor((min(a.x, b.x) - margin) / pitch)
    last_column = floor((max(a.x, b.x) + margin) / pitch)
    first_row = floor((min(a.y, b.y) - margin) / pitch)
    last_row = floor((max(a.y, b.y) + margin) / pitch)
    for column in range(first_column, last_column + 1):
        for row in range(first_row, last_row + 1):
            yield column, row


def _nearby(
    first: tuple, second: tuple, margin: float
) -> Iterator[tuple[Point, Point, Point, Point]]:
    """Index bounding boxes so dense source samples stay practical to check."""
    pitch = max(25.0, margin)
    grid = defaultdict(list)
    for index, (c, d) in enumerate(second):
        for cell in _cells(c, d, pitch, 0):
            grid[cell].append(index)
    for a, b in first:
        indices = {index for cell in _cells(a, b, pitch, margin) for index in grid.get(cell, ())}
        for index in sorted(indices):
            c, d = second[index]
            if _boxes_overlap(a, b, c, d, margin):
                yield a, b, c, d


def _intersection(
    first: tuple,
    second: tuple,
    shared: tuple[Point, ...],
    tol: float,
    contacts: tuple[JunctionContact, ...] = (),
) -> bool:
    for a, b, c, d in _nearby(first, second, tol):
        if _proper_crossing(a, b, c, d):
            if not contacts:
                return True
            side_a, side_b = _cross(c, d, a), _cross(c, d, b)
            ratio = side_a / (side_a - side_b)
            crossing = Point(a.x + ratio * (b.x - a.x), a.y + ratio * (b.y - a.y))
            if not any(contact.includes(crossing) for contact in contacts):
                return True
        for point, left, right in ((a, c, d), (b, c, d), (c, a, b), (d, a, b)):
            if (
                _point_to_segment(point, left, right) <= tol
                and all(point.distance_to(port) > tol for port in shared)
                and not any(contact.includes(point) for contact in contacts)
            ):
                return True
    return False


def validate(
    layout: Layout,
    *,
    junction_contacts: tuple[JunctionContact, ...] = (),
) -> tuple[Finding, ...]:
    """Return diagnostics, with optional local contacts for declared junctions."""
    contacts_by_pair = defaultdict(list)
    for junction in junction_contacts:
        pair = tuple(sorted((junction.first, junction.second)))
        contacts_by_pair[pair].append(junction)
    findings = []
    rules = layout.rules
    routes = {}
    owners = {}
    ports = {}
    for element in layout.elements:
        local = {port.id: port.pose for port in element.ports}
        ports.update(local)
        for route in element.routes:
            routes[route.id] = route
            owners[route.id] = element.id
            first, last = route.curves[0], route.curves[-1]
            for port_id, pose, turn in ((route.entry, first.start, pi), (route.exit, last.end, 0)):
                port = local.get(port_id)
                if port is None or port.point.distance_to(pose.point) > rules.endpoint_mm:
                    findings.append(Finding("GEO-001", route.id, f"position at port {port_id}"))
                elif abs(angle_delta(port.heading, pose.heading + turn)) > rules.tangent_rad:
                    findings.append(Finding("GEO-002", route.id, f"tangent at port {port_id}"))
            for a, b in pairwise(route.curves):
                if a.end.point.distance_to(b.start.point) > rules.endpoint_mm:
                    findings.append(Finding("GEO-001", route.id, "gap between curves"))
                if abs(angle_delta(a.end.heading, b.start.heading)) > rules.tangent_rad:
                    findings.append(Finding("GEO-002", route.id, "kink between curves"))
                if (
                    a.has_analytic_curvature
                    and b.has_analytic_curvature
                    and (not isinstance(a, (Arc, Line)) or not isinstance(b, (Arc, Line)))
                    and abs(a.curvature_at(a.length) - b.curvature_at(0)) > rules.curvature_per_mm
                ):
                    findings.append(Finding("GEO-003", route.id, "curvature step at transition"))
            for curve in route.curves:
                if not curve.has_analytic_curvature:
                    findings.append(
                        Finding(
                            "GEO-009",
                            route.id,
                            "curvature unverified on sampled source",
                            "advisory" if route.allow_reverse else "mandatory",
                        )
                    )
                    continue
                maximum = max(abs(curve.curvature_at(0)), abs(curve.curvature_at(curve.length)))
                if maximum and 1 / maximum < rules.min_radius_mm:
                    findings.append(Finding("GEO-004", route.id, f"radius {1 / maximum:.3f} mm"))
                at = curve.length / 2
                numeric = numerical_curvature(curve, at, min(0.5, at / 3))
                if abs(numeric - curve.curvature_at(at)) > max(
                    rules.curvature_per_mm, maximum * 1e-4
                ):
                    findings.append(Finding("GEO-008", route.id, "numerical curvature disagrees"))
            if curvature_reverses(
                tuple((curve, True) for curve in route.curves),
                rules.curvature_per_mm,
                rules.reverse_min_straight_mm,
            ):
                severity = "preference" if route.allow_reverse else "mandatory"
                findings.append(Finding("GEO-005", route.id, "reverse curvature", severity))
    for link in layout.connections:
        a, b = ports.get(link.a), ports.get(link.b)
        label = f"{link.a}/{link.b}"
        if a is None or b is None or a.point.distance_to(b.point) > rules.endpoint_mm:
            findings.append(Finding("GEO-001", label, "disconnected ports"))
        elif abs(angle_delta(a.heading, b.heading + pi)) > rules.tangent_rad:
            findings.append(Finding("GEO-002", label, "connected ports do not share a tangent"))

    segments = {name: _segments(route, rules.sample_step_mm) for name, route in routes.items()}
    joined = {(link.a, link.b) for link in layout.connections}
    joined |= {(b, a) for a, b in joined}
    for first_id, second_id in combinations(sorted(routes), 2):
        if owners[first_id] == owners[second_id]:
            continue
        first, second = routes[first_id], routes[second_id]
        shared = tuple(
            ports[a].point
            for a in (first.entry, first.exit)
            for b in (second.entry, second.exit)
            if (a, b) in joined and a in ports
        )
        if _intersection(
            segments[first_id],
            segments[second_id],
            shared,
            rules.endpoint_mm,
            tuple(contacts_by_pair.get((first_id, second_id), ())),
        ):
            findings.append(
                Finding("GEO-006", f"{first_id}/{second_id}", "unintended intersection")
            )
    for check in layout.spacing:
        if check.first not in routes or check.second not in routes:
            findings.append(Finding("CLR-001", check.id, "missing spacing route"))
            continue
        short = any(
            _proper_crossing(a, b, c, d)
            or min(
                _point_to_segment(a, c, d),
                _point_to_segment(b, c, d),
                _point_to_segment(c, a, b),
                _point_to_segment(d, a, b),
            )
            < check.minimum_mm - rules.endpoint_mm
            for a, b, c, d in _nearby(
                segments[check.first], segments[check.second], check.minimum_mm
            )
        )
        if short:
            findings.append(Finding("CLR-001", check.id, f"below {check.minimum_mm:g} mm"))

    for feature in layout.features:
        if feature.kind in ("room", "obstacle"):
            if len(feature.points) < 3:
                findings.append(Finding("CLR-002", feature.id, "needs a polygon"))
            else:
                outside_room = feature.kind == "room"
                for key, sections in segments.items():
                    if any(
                        _inside(point, feature.points) != outside_room
                        for section in sections
                        for point in section
                    ):
                        findings.append(Finding("CLR-002", key, f"conflicts with {feature.id}"))
        if feature.usable_mm:
            route = routes.get(feature.route)
            if route is None or feature.usable_mm[0] < 0 or feature.usable_mm[1] > route.length:
                findings.append(
                    Finding("OPS-001", feature.id, "usable section outside track route")
                )
    for movement in layout.movements:
        findings.extend(
            Finding("OPS-002", movement.id, issue) for issue in assess(layout, movement).problems
        )
        chain = tuple(
            (curve, step.forward)
            for step in movement.steps
            if step.route in routes
            for curve in (
                routes[step.route].curves if step.forward else reversed(routes[step.route].curves)
            )
        )
        if movement.no_reverse:
            if any(not curve.has_analytic_curvature for curve, _ in chain):
                findings.append(
                    Finding("GEO-009", movement.id, "cannot certify no reverse curvature")
                )
            if curvature_reverses(chain, rules.curvature_per_mm, rules.reverse_min_straight_mm):
                findings.append(Finding("GEO-005", movement.id, "reverse curvature"))
    return tuple(
        sorted(findings, key=lambda finding: (finding.rule, finding.subject, finding.detail))
    )


def blocking(findings: tuple[Finding, ...]) -> tuple[Finding, ...]:
    return tuple(finding for finding in findings if finding.severity == "mandatory")
