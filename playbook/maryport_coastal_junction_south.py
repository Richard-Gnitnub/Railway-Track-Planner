"""Fit the south coastal turnout to the accepted Maryport Up main."""

from itertools import pairwise
from math import asin, atan2, cos, hypot, sin, sqrt

from maryport_coastal_junction_geometry import Junction, coast_pose
from maryport_se_helix import RADIUS, Reference

from railway_track_planner.geometry import Arc, Line, Point, Pose

TOE_Y = 400
COAST_JOIN_Y = 1360


def south_junction(reference: Reference) -> Junction:
    """Fit two opposed R600 bends and an intervening straight, northbound."""
    index, a, b = next(
        (index, a, b)
        for index, (a, b) in enumerate(pairwise(reference.tracks["UP"]))
        if b[1] <= TOE_Y < a[1] and b[0] > 2050
    )
    fraction = (TOE_Y - b[1]) / (a[1] - b[1])
    start = Pose(
        Point(b[0] + fraction * (a[0] - b[0]), TOE_Y),
        atan2(a[1] - b[1], a[0] - b[0]),
    )
    end = coast_pose(COAST_JOIN_Y, northbound=True)

    # The tangent line is the internal common tangent of the opposed circles.
    west_centre = Point(
        start.x - RADIUS * sin(start.heading), start.y + RADIUS * cos(start.heading)
    )
    east_centre = Point(end.x + RADIUS * sin(end.heading), end.y - RADIUS * cos(end.heading))
    dx, dy = east_centre.x - west_centre.x, east_centre.y - west_centre.y
    separation = hypot(dx, dy)
    if separation <= 2 * RADIUS:
        raise ValueError("The south turnout circles do not leave room for an internal tangent")
    bearing = atan2(dy, dx) + asin(2 * RADIUS / separation)
    straight = sqrt(separation**2 - (2 * RADIUS) ** 2)
    if straight < 260 or bearing <= max(start.heading, end.heading):
        raise ValueError("The south turnout lost its 260 mm straight between opposed bends")
    first = Arc(start, RADIUS * (bearing - start.heading), 1 / RADIUS)
    tangent = Line(first.end, straight)
    second = Arc(tangent.end, RADIUS * (bearing - end.heading), -1 / RADIUS)
    return Junction("South", (first, tangent, second), index)
