"""Tangent fit from the fixed north approach to the coastal single line."""

from itertools import pairwise
from math import atan2, cos, pi, sin

from maryport_coastal_junction_geometry import Junction, coast_pose
from maryport_se_helix import Reference

from railway_track_planner.geometry import Arc, Line, Point, Pose, angle_delta

TOE_Y = 2856.0
COAST_JOIN_Y = 1870.0
TURN_RADIUS = 600.0
SEPARATING_STRAIGHT = 260.0


def north_junction(reference: Reference) -> Junction:
    """Match the accepted Up chord and the scenic arc without a bearing kink."""
    host_index, first, last = next(
        (index, a, b)
        for index, (a, b) in enumerate(pairwise(reference.tracks["UP"]))
        if a[0] > 2300 and a[1] >= TOE_Y > b[1]
    )
    fraction = (TOE_Y - first[1]) / (last[1] - first[1])
    toe = Pose(
        Point(first[0] + fraction * (last[0] - first[0]), TOE_Y),
        atan2(last[1] - first[1], last[0] - first[0]),
    )
    destination = coast_pose(COAST_JOIN_Y, northbound=False)
    final_heading = angle_delta(destination.heading, 0.0)

    def tangent_vector(bearing: float) -> tuple[float, float]:
        # Subtract the displacements of both curves. The remainder must lie
        # along the common tangent at this bearing.
        dx = (
            destination.x
            - toe.x
            + TURN_RADIUS * (2 * sin(bearing) - sin(toe.heading) - sin(final_heading))
        )
        dy = (
            destination.y
            - toe.y
            + TURN_RADIUS * (cos(toe.heading) + cos(final_heading) - 2 * cos(bearing))
        )
        return -sin(bearing) * dx + cos(bearing) * dy, cos(bearing) * dx + sin(bearing) * dy

    # Keep the full transfer southbound. Within this bracket the perpendicular
    # error changes sign once and the solution points along the route.
    low, high = final_heading - pi / 8, final_heading
    low_error, _ = tangent_vector(low)
    high_error, _ = tangent_vector(high)
    if low_error * high_error >= 0:
        raise ValueError("The north coastal reverse curves no longer enclose the tangent fit")
    for _ in range(52):
        middle = (low + high) / 2
        error, _ = tangent_vector(middle)
        if error * low_error > 0:
            low = middle
        else:
            high = middle
    bearing = (low + high) / 2
    _, straight_length = tangent_vector(bearing)
    if straight_length < SEPARATING_STRAIGHT:
        raise ValueError("The north coastal fit loses the separating straight")

    turnout_side = Arc(toe, TURN_RADIUS * (toe.heading - bearing), -1 / TURN_RADIUS)
    straight = Line(turnout_side.end, straight_length)
    coast_side = Arc(straight.end, TURN_RADIUS * (final_heading - bearing), 1 / TURN_RADIUS)
    if (
        coast_side.end.point.distance_to(destination.point) > 1e-7
        or abs(angle_delta(coast_side.end.heading, destination.heading)) > 1e-9
    ):
        raise ValueError("The north coastal fit misses its scenic arc")
    return Junction(
        "North",
        (turnout_side, straight, coast_side),
        host_index,
    )
