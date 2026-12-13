"""Scoped refitting and semantic regression against an immutable planning revision."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from math import cos, pi, sin, tan

from .geometry import Arc, Line, Point, Pose, angle_delta
from .model import Element, Layout, TrackRoute, identifier, keys, number
from .storage import layout_hash
from .validation import blocking, validate


@dataclass(frozen=True)
class ChangeReport:
    changed: tuple[str, ...]
    violations: tuple[str, ...]

    def as_dict(self) -> dict:
        return {"changed": list(self.changed), "violations": list(self.violations)}


def compare(baseline: Layout, candidate: Layout, scope: set[str]) -> ChangeReport:
    """Allow geometry changes only in declared adjustable elements or features."""
    old = baseline.as_dict()
    new = candidate.as_dict()
    if baseline.id != candidate.id:
        return ChangeReport((), ("candidate belongs to another layout",))
    changes = []
    violations = []
    for field in ("intent", "profile", "rules", "connections", "movements", "spacing"):
        if old[field] != new[field]:
            violations.append(f"protected layout field changed: {field}")
    discovered = set()
    for group in ("elements", "features"):
        before = {item["id"]: item for item in old[group]}
        after = {item["id"]: item for item in new[group]}
        discovered.update(before)
        for identity in sorted(before.keys() ^ after.keys()):
            violations.append(f"identity added or removed: {identity}")
        for identity in sorted(before.keys() & after.keys()):
            left, right = before[identity], after[identity]
            if identity in scope and not left["adjustable"]:
                violations.append(f"locked record in declared scope: {identity}")
            if left != right:
                changes.append(identity)
                if identity not in scope or not left["adjustable"]:
                    violations.append(f"unauthorised change: {identity}")
                for field in ("kind", "label", "adjustable", "handedness", "toe", "crossing_rad"):
                    if left.get(field) != right.get(field):
                        violations.append(f"{identity}: protected {field} changed")
                if group == "elements":
                    if left["ports"] != right["ports"]:
                        violations.append(f"{identity}: boundary ports changed")

                    def metadata(records: list) -> list:
                        return [
                            {key: value for key, value in record.items() if key != "curves"}
                            for record in records
                        ]

                    if metadata(left["routes"]) != metadata(right["routes"]):
                        violations.append(f"{identity}: route identities or relationships changed")
                elif left["route"] != right["route"]:
                    violations.append(f"{identity}: track association changed")
    violations.extend(
        f"unknown scope identity: {identity}" for identity in sorted(scope - discovered)
    )
    if changes and baseline.revision == candidate.revision:
        violations.append("changed candidate needs a new revision")
    return ChangeReport(tuple(changes), tuple(violations))


@dataclass(frozen=True)
class FilletRequest:
    """Structured form of a nominal move-towards instruction."""

    baseline_sha256: str
    revision: str
    element: str
    route: str
    reference: str
    min_radius_mm: float
    max_radius_mm: float
    step_mm: float

    @classmethod
    def parse(cls, data: dict) -> FilletRequest:
        names = (
            "baseline_sha256 revision element route reference min_radius_mm max_radius_mm step_mm"
        )
        keys(data, names)
        text = [identifier(data[name]) for name in names.split()[:5]]
        limits = [number(data[name]) for name in names.split()[5:]]
        result = cls(*text, *limits)
        if not 0 < result.min_radius_mm <= result.max_radius_mm or result.step_mm <= 0:
            raise ValueError(
                "fillet search requires positive radii, ordered bounds and a positive step"
            )
        if (result.max_radius_mm - result.min_radius_mm) / result.step_mm > 5000:
            raise ValueError("fillet search exceeds 5,001 intervals")
        return result


def _fillet(start: Pose, end: Pose, radius: float) -> tuple[Line, Arc, Line]:
    turn = angle_delta(end.heading, start.heading)
    if abs(turn) < 1e-8 or abs(turn) > pi - 1e-8:
        raise ValueError("boundary tangents need a unique tangent intersection")
    dx, dy = end.x - start.x, end.y - start.y
    approach = (dx * sin(end.heading) - dy * cos(end.heading)) / sin(turn)
    departure = (dy * cos(start.heading) - dx * sin(start.heading)) / sin(turn)
    cut = radius * tan(abs(turn) / 2)
    if min(approach, departure) <= cut:
        raise ValueError("fillet exceeds the fixed tangent approach envelope")
    first = Line(start, approach - cut)
    middle = Arc(first.end, radius * abs(turn), (1 if turn > 0 else -1) / radius)
    return first, middle, Line(middle.end, departure - cut)


def _replace_route(
    baseline: Layout, element: Element, route: TrackRoute, request: FilletRequest, curves: tuple
) -> Layout:
    replacement = replace(
        element,
        routes=tuple(
            replace(item, curves=curves) if item.id == route.id else item for item in element.routes
        ),
    )
    return replace(
        baseline,
        revision=request.revision,
        elements=tuple(
            replacement if item.id == element.id else item for item in baseline.elements
        ),
    )


def propose(baseline: Layout, request: FilletRequest) -> tuple[Layout | None, dict]:
    """Search a bounded radius grid and retain the closest valid toe to a fixed reference."""
    source_hash = layout_hash(baseline)
    if request.baseline_sha256 != source_hash or request.revision == baseline.revision:
        raise ValueError(
            "request must pin the accepted baseline and set a different candidate revision"
        )
    element = next((item for item in baseline.elements if item.id == request.element), None)
    reference = next((item for item in baseline.features if item.id == request.reference), None)
    if element is None or not element.adjustable or reference is None or reference.adjustable:
        raise ValueError("fillet requires one adjustable element and one fixed reference")
    route = next((item for item in element.routes if item.id == request.route), None)
    if route is None or tuple(type(curve) for curve in route.curves) != (Line, Arc, Line):
        raise ValueError("fillet requires an existing line–arc–line route")
    if len(reference.points) != 1:
        raise ValueError("fillet reference must be a single point")

    start, end = route.curves[0].start, route.curves[-1].end

    def distance(point: Point) -> float:
        dx, dy = point.x - reference.points[0].x, point.y - reference.points[0].y
        return abs(dx * cos(start.heading) + dy * sin(start.heading))

    original = distance(route.curves[1].start.point)
    count = int((request.max_radius_mm - request.min_radius_mm) / request.step_mm)
    options = sorted(
        {request.min_radius_mm + index * request.step_mm for index in range(count + 1)}
        | {request.max_radius_mm}
    )
    rejected = Counter()
    best = None
    score = original
    best_radius = None
    changed = ()
    for radius in options:
        try:
            curves = _fillet(start, end, radius)
        except ValueError as error:
            rejected[str(error)] += 1
            continue
        separation = distance(curves[1].start.point)
        if separation >= original - baseline.rules.endpoint_mm:
            rejected["does not improve longitudinal separation"] += 1
            continue
        candidate = _replace_route(baseline, element, route, request, curves)
        comparison = compare(baseline, candidate, {element.id})
        strict_movements = tuple(
            replace(movement, no_reverse=True)
            if any(step.route == route.id for step in movement.steps)
            else movement
            for movement in candidate.movements
        )
        findings = blocking(validate(replace(candidate, movements=strict_movements)))
        if comparison.violations or findings:
            rejected.update(set(comparison.violations) | {item.rule for item in findings})
            continue
        if separation < score:
            best, score, best_radius, changed = candidate, separation, radius, comparison.changed
    report = {
        "baseline_sha256": source_hash,
        "baseline_revision": baseline.revision,
        "candidate_revision": request.revision if best else None,
        "candidate_sha256": layout_hash(best) if best else None,
        "status": "candidate" if best else "baseline retained",
        "changed": list(changed),
        "authorised_elements": [element.id],
        "fixed_reference": reference.id,
        "original_separation_mm": original,
        "candidate_separation_mm": score if best else None,
        "radius_mm": best_radius,
        "alternatives_examined": len(options),
        "rejected_by": dict(sorted(rejected.items())),
    }
    return best, report
