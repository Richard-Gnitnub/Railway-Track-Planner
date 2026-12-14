"""Shared datums for the Maryport single-track coastal junction study."""

from dataclasses import dataclass
from itertools import pairwise
from math import atan2, pi, sqrt

from maryport_coastal_shelf import (
    COAST_BOW,
    COAST_CENTRES,
    COAST_HALF_SPAN,
    COAST_NEAR_X,
    SECTION_Y,
)

from railway_track_planner.geometry import Curve, Point, Pose

COAST_RADIUS = (COAST_HALF_SPAN**2 + COAST_BOW**2) / (2 * COAST_BOW) - COAST_CENTRES
COAST_X = COAST_NEAR_X + COAST_CENTRES


@dataclass(frozen=True)
class Junction:
    name: str
    pieces: tuple[Curve, ...]
    host_index: int


def coast_pose(y: float, *, northbound: bool) -> Pose:
    """Point and tangent on the prior single coastal road, at a given room station."""
    offset = y - SECTION_Y
    rise = sqrt(COAST_RADIUS**2 - offset**2)
    x = COAST_X + COAST_RADIUS - rise
    heading = atan2(rise, offset)
    return Pose(Point(x, y), heading if northbound else heading + pi)


def widened_board(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Replace only the trial east fascia segment, preserving the source polygon."""
    from maryport_coastal_shelf import (
        NORTH,
        NORTH_FULL,
        OLD_FASCIA_X,
        SOUTH,
        SOUTH_FULL,
        new_fascia_x,
    )

    changed = []
    for a, b in pairwise(points):
        x, y = a
        if x == OLD_FASCIA_X and b[0] == OLD_FASCIA_X:
            ends = sorted(
                (
                    cut
                    for cut in (SOUTH, SOUTH_FULL, NORTH_FULL, NORTH)
                    if min(y, b[1]) < cut < max(y, b[1])
                ),
                reverse=y > b[1],
            )
            for source_y in (y, *ends):
                rim = new_fascia_x(source_y) if SOUTH <= source_y <= NORTH else x
                changed.append((rim, source_y))
        else:
            changed.append(a)
    changed.append(changed[0])
    return changed
