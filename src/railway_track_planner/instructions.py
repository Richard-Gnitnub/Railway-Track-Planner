"""Translate the supported local-move instruction into a reviewable request."""

import re

from .editing import FilletRequest
from .geometry import Arc, Line
from .model import Layout
from .storage import layout_hash

_MOVE = re.compile(
    r"[Mm]ove\s+(\S+)\s+closer\s+to\s+(\S+)\s+without\s+(?:introducing\s+)?reverse curvature\s*\.?"
)


def translate(
    baseline: Layout, instruction: str, revision: str, minimum: float, maximum: float, step: float
) -> FilletRequest:
    match = _MOVE.fullmatch(instruction.strip())
    if match is None:
        raise ValueError(
            "expected 'Move TARGET closer to REFERENCE without introducing reverse curvature'"
        )
    target, reference = match.groups()
    element = next(
        (item for item in baseline.elements if item.id == target and item.adjustable), None
    )
    datum = next(
        (
            item
            for item in baseline.features
            if item.id == reference and not item.adjustable and len(item.points) == 1
        ),
        None,
    )
    if element is None or datum is None:
        raise ValueError(
            "instruction requires an adjustable target and a fixed point reference by ID"
        )
    routes = [
        route
        for route in element.routes
        if tuple(type(curve) for curve in route.curves) == (Line, Arc, Line)
    ]
    if len(routes) != 1:
        raise ValueError(
            "instruction requires exactly one supported line–arc–line route on the target"
        )
    return FilletRequest.parse(
        {
            "baseline_sha256": layout_hash(baseline),
            "revision": revision,
            "element": target,
            "route": routes[0].id,
            "reference": reference,
            "min_radius_mm": minimum,
            "max_radius_mm": maximum,
            "step_mm": step,
        }
    )
