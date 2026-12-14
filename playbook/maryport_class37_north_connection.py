"""Keep XO2 and drift its common road onto the north wall-side door rail."""

from math import cos, floor, pi, sin

from maryport_class37_scene import COACH_BODY_MM, coach_band
from maryport_class37_single import anchor_station, sampled, section_trace
from maryport_east_lift_connection import check, distance, shape
from maryport_se_helix import RADIUS, STATE, Reference, compact
from maryport_se_helix_supports import inside

from railway_track_planner.geometry import Arc, Line, Point, Polyline, Pose, angle_delta
from railway_track_planner.maryport_operations import MaryportOperations, load_operations
from railway_track_planner.model import Connection
from railway_track_planner.operations import Traversal, find_traversal_path


def _curves(toe: Point, joint: Point) -> tuple[Arc, Line, Arc]:
    """Centre a tangent reverse curve with a full coach-body straight."""
    offset = joint.y - toe.y
    low, high = 0.0, pi / 4
    for _ in range(52):
        middle = (low + high) / 2
        rise = 2 * RADIUS * (1 - cos(middle)) + COACH_BODY_MM * sin(middle)
        if rise < offset:
            low = middle
        else:
            high = middle
    angle = (low + high) / 2
    run = 2 * RADIUS * sin(angle) + COACH_BODY_MM * cos(angle)
    margin = (joint.x - toe.x - run) / 2
    if offset <= 0 or margin <= 0:
        raise ValueError("The north wall-side drift no longer fits the fixed tangent window")
    start = Pose(Point(toe.x + margin, toe.y), 0)
    first = Arc(start, RADIUS * angle, 1 / RADIUS)
    tangent = Line(first.end, COACH_BODY_MM)
    last = Arc(tangent.end, RADIUS * angle, -1 / RADIUS)
    if last.end.point.distance_to(Point(joint.x - margin, joint.y)) > 1e-6:
        raise ValueError("The drift misses the accepted wall-side tangent")
    return first, tangent, last


def _verify_moves(
    operations: MaryportOperations, start: float, finish: float, length: float
) -> None:
    """Test the two north feeders independently of the rest of the room loop."""
    sections = {section.id: section for section in operations.sections}
    inner, outer = sections["UP.route.2"], sections["DOWN.route.5"]
    proposed = [
        sections[route].traversal() for route in ("UP.route.1", "DOWN.route.4", "XO2.route")
    ]
    proposed.extend(
        (
            Traversal("north.inner.stub", inner.entry, "north.inner.end", start - inner.start_mm),
            Traversal("north.wall.drift", "north.drift.start", "north.drift.end", length),
            Traversal("north.outer.stub", "north.outer.start", outer.exit, outer.end_mm - finish),
        )
    )
    links = (
        *operations.connections,
        Connection("north.inner.end", "north.drift.start"),
        Connection("north.drift.end", "north.outer.start"),
    )
    for fitted in (True, False):
        active = [*proposed, sections["NE-DOWN.insert"].traversal()] if fitted else proposed
        east = "NE-DOWN.east.deck"
        ports = {east, *(port for route in active for port in (route.entry, route.exit))}
        for west, uses_xo2 in (("UP.start", False), ("T2.common", True)):
            for a, b in ((west, east), (east, west)):
                move = find_traversal_path(active, links, ports, a, b)
                if not fitted:
                    if move is not None:
                        raise ValueError("The north route requires the fitted wall-side door span")
                    continue
                if move is None:
                    raise ValueError("A west approach lost its route to the wall-side insert")
                steps = {step.route for step in move.steps}
                if "north.wall.drift" not in steps or ("XO2.route" in steps) != uses_xo2:
                    raise ValueError("A north approach no longer follows the intended XO2 movement")


def north_wall_connection(reference: Reference, north_toe: Point | None = None) -> dict:
    """Retain both feeders at XO2 and join the accepted wall-side door span."""
    operations = load_operations(STATE)
    routes = {
        route.id: route.curves[0]
        for element in operations.layout.elements
        for route in element.routes
    }
    up, down = routes["UP.route"], routes["DOWN.route"]
    if not isinstance(up, Polyline) or not isinstance(down, Polyline):
        raise ValueError("The drift fit needs the accepted sampled main lines")
    xo2_up = next(turnout for turnout in operations.turnouts if turnout.id == "XO2-UP")
    xo2_down = next(turnout for turnout in operations.turnouts if turnout.id == "XO2-DOWN")
    inner_joint = next(span for span in operations.lift_out_spans if span.route == "UP.route")
    outer_joint = next(span for span in operations.lift_out_spans if span.route == "DOWN.route")
    toe = up.pose_at(xo2_up.station_mm).point
    joint = down.pose_at(outer_joint.start_mm).point
    curves = _curves(toe, joint)
    start, finish = curves[0].start.point, curves[-1].end.point
    start_mm = anchor_station(reference.tracks["UP"], start)
    finish_mm = anchor_station(reference.tracks["DOWN"], finish)
    if (
        abs(angle_delta(up.pose_at(start_mm).heading, curves[0].start.heading)) > 1e-6
        or abs(angle_delta(down.pose_at(finish_mm).heading, curves[-1].end.heading)) > 1e-6
    ):
        raise ValueError("The north wall-side drift no longer joins two eastward tangents")

    points = sampled(curves)
    board = reference.features["FIXED-BOARD"]
    door = compact(reference.features["NE-DOOR-SWING"], 0.02)
    door_clear = floor(min(distance(point, door) for point in points) - coach_band(RADIUS) - 1.02)
    if door_clear <= 0 or not all(inside(point, board) for point in points):
        raise ValueError("The drift leaves the fixed board or approaches the door sweep")
    north_end = (
        outer_joint.end_mm
        if north_toe is None
        else anchor_station(reference.tracks["DOWN"], north_toe)
    )
    if north_end < outer_joint.end_mm:
        raise ValueError("The wall-side east junction lies on the removable door span")
    length = sum(c.length for c in curves)
    _verify_moves(operations, start_mm, finish_mm, length)

    through = [
        *section_trace(up, xo2_up.station_mm, start_mm),
        *points[1:],
        *section_trace(down, finish_mm, north_end)[1:],
    ]
    entry_margin = start.x - toe.x
    joint_margin = joint.x - finish.x
    return {
        "start_xy": (start.x, start.y),
        "end_xy": (finish.x, finish.y),
        "usable_window": joint.x - toe.x,
        "run_mm": finish.x - start.x,
        "rail_mm": length,
        "toe_margin_mm": entry_margin,
        "joint_margin_mm": joint_margin,
        "door_clear_mm": door_clear,
        "shapes": [
            shape(
                "single-approach",
                "North single road from XO2 via the wall-side fitted insert",
                compact(through),
            ),
            shape(
                "turnout",
                "Existing XO2, with both west feeder roads",
                compact(reference.tracks["XO2"]),
            ),
            shape("approach", "Plain R600 wallward drift on the fixed board", compact(points)),
            shape(
                "withdrawn",
                "Former direct outer leg east of XO2, unavailable before the drift joins",
                compact(section_trace(down, xo2_down.station_mm, finish_mm)),
            ),
            shape(
                "withdrawn",
                "Former inner road through the door, unavailable after the wallward drift",
                compact(section_trace(up, start_mm, inner_joint.end_mm)),
            ),
        ],
        "checks": [
            check(
                "North wall-side single connection",
                f"Shift {joint.y - toe.y:.1f} mm wallward on two R600 bends with a {COACH_BODY_MM} mm "
                f"intermediate tangent. The drift uses {finish.x - start.x:.1f} of {joint.x - toe.x:.1f} mm, "
                f"leaving {entry_margin:.1f} mm after the XO2 toe and {joint_margin:.1f} mm before the door joint. "
                f"Its trial stock envelope clears the door sweep by at least {door_clear} mm on the fixed board.",
                "pass",
            ),
            check(
                "XO2 and the fitted wall-side insert",
                "Both west feeders reach the wall-side door rail in both directions through the common road. "
                "The outer feeder crosses existing XO2 before the drift. Fit the wall-side insert and close the door to run. "
                "Verify the XO2 hardware, rail-end work and actual coach swept clearance at detailed design.",
                "review",
            ),
        ],
    }
