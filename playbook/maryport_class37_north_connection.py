"""Replace XO2 with one north turnout on the wall-side through road."""

from itertools import accumulate, pairwise
from math import atan, cos, floor, sin, tan

from maryport_class37_scene import coach_band
from maryport_class37_single import SAMPLE_STEP, anchor_station, sampled, section_trace
from maryport_east_lift_connection import check, distance, shape
from maryport_se_helix import RADIUS, STATE, Reference, compact
from maryport_se_helix_supports import inside

from railway_track_planner.geometry import Arc, Line, Point, Polyline, Pose, angle_delta
from railway_track_planner.maryport_operations import MaryportOperations, load_operations
from railway_track_planner.model import Connection
from railway_track_planner.operations import Traversal, find_traversal_path

BRANCH_RADIUS = 1200.0
TARGET_CROSSING_NUMBER = 8
INNER_SEARCH_MM = 180.0
OUTLINE_TOLERANCE = 0.02


def _inner_join(up: Polyline, former_inner_toe: float) -> tuple[float, Pose]:
    """Find the imported west curve chord nearest the nominal vee heading."""
    chords = list(pairwise(up.points))
    stations = list(accumulate((a.distance_to(b) for a, b in chords), initial=0.0))
    desired = atan(1 / TARGET_CROSSING_NUMBER)
    joins = (
        (station, up.pose_at(station))
        for a, b in pairwise(stations)
        if former_inner_toe - INNER_SEARCH_MM < (station := (a + b) / 2) < former_inner_toe
    )
    return min(joins, key=lambda candidate: abs(angle_delta(candidate[1].heading, desired)))


def _turnout_branch(inner: Pose, wall_y: float, gauge: float) -> tuple[Line, Arc, Point]:
    """Fit a tangent and closure arc, with the nominal vee on the tangent."""
    heading = inner.heading
    rise = wall_y - inner.y
    curve_rise = BRANCH_RADIUS * (1 - cos(heading))
    tangent = (rise - curve_rise) / sin(heading)
    vee = (rise - gauge / 2 * (1 + 1 / cos(heading))) / sin(heading)
    if not 0 < vee < tangent:
        raise ValueError("The north turnout vee no longer lies on the diverging tangent")
    lead = Line(inner, tangent)
    closure = Arc(lead.end, BRANCH_RADIUS * heading, -1 / BRANCH_RADIUS)
    # Offset the tangent centreline analytically to the inner branch's wall-side gauge line.
    crossing = Point(inner.x + vee * cos(heading), wall_y - gauge / 2)
    return lead, closure, crossing


def _verify_moves(
    operations: MaryportOperations, inner_join: float, toe_station: float, branch_length: float
) -> None:
    """Test the two west feeders against the single turnout and removable insert."""
    sections = {section.id: section for section in operations.sections}
    inner = sections["UP.route.1"]
    normal, common = sections["DOWN.route.4"], sections["DOWN.route.5"]
    insert = sections["NE-DOWN.insert"].traversal()
    routes = [
        Traversal(
            "north.inner.feeder", inner.entry, "north.inner.west", inner_join - inner.start_mm
        ),
        Traversal(
            "north.turnout.diverge", "north.inner.east", "north.turnout.branch", branch_length
        ),
        Traversal(
            "north.outer.normal",
            normal.entry,
            "north.turnout.normal",
            toe_station - normal.start_mm,
        ),
        Traversal(
            "north.outer.common", "north.turnout.common", common.exit, common.end_mm - toe_station
        ),
    ]
    links = (
        *operations.connections,
        Connection("north.inner.west", "north.inner.east"),
        Connection("north.turnout.normal", "north.turnout.common"),
        Connection("north.turnout.branch", "north.turnout.common"),
    )
    east = insert.exit
    for fitted in (True, False):
        active = [*routes, insert] if fitted else routes
        ports = {east, *(port for route in active for port in (route.entry, route.exit))}
        for west, diverges in ((inner.entry, True), (normal.entry, False)):
            for a, b in ((west, east), (east, west)):
                path = find_traversal_path(active, links, ports, a, b)
                if (path is not None) != fitted:
                    raise ValueError(
                        "The north turnout movement disagrees with the door insert state"
                    )
                if path is not None:
                    uses_branch = any(step.route == "north.turnout.diverge" for step in path.steps)
                    if uses_branch != diverges:
                        raise ValueError("The north feeder uses the wrong turnout road")
        if find_traversal_path(active, links, ports, inner.entry, normal.entry) is not None:
            raise ValueError("The turnout cannot link its two west feeders without a reversal")


def north_wall_connection(reference: Reference, north_toe: Point | None = None) -> dict:
    """Fit the north turnout and retain the accepted wall-side door route."""
    operations = load_operations(STATE)
    routes = {
        route.id: route.curves[0]
        for element in operations.layout.elements
        for route in element.routes
    }
    up, down = routes["UP.route"], routes["DOWN.route"]
    if not isinstance(up, Polyline) or not isinstance(down, Polyline):
        raise ValueError("The north turnout fit needs the accepted sampled main lines")
    former_inner = next(turnout for turnout in operations.turnouts if turnout.id == "XO2-UP")
    former_outer = next(turnout for turnout in operations.turnouts if turnout.id == "XO2-DOWN")
    inner_joint = next(span for span in operations.lift_out_spans if span.route == "UP.route")
    outer_joint = next(span for span in operations.lift_out_spans if span.route == "DOWN.route")
    joint = down.pose_at(outer_joint.start_mm).point

    inner_station, inner = _inner_join(up, former_inner.station_mm)
    lead, closure, crossing = _turnout_branch(inner, joint.y, operations.layout.profile.gauge_mm)
    toe = closure.end.point
    toe_station = anchor_station(reference.tracks["DOWN"], toe)
    if toe_station >= outer_joint.start_mm or abs(down.pose_at(toe_station).heading) > 1e-8:
        raise ValueError("The north turnout needs the wall-side tangent west of the door joint")
    if BRANCH_RADIUS < RADIUS:
        raise ValueError("The north turnout closure radius is too tight")

    points = sampled((lead, closure))
    board = compact(reference.features["FIXED-BOARD"], OUTLINE_TOLERANCE)
    door = compact(reference.features["NE-DOOR-SWING"], OUTLINE_TOLERANCE)
    budget = coach_band(RADIUS) + SAMPLE_STEP / 2 + OUTLINE_TOLERANCE
    board_clear, door_clear = (
        floor(min(distance(point, outline) for point in points) - budget)
        for outline in (board, door)
    )
    if min(board_clear, door_clear) <= 0 or not all(inside(point, board) for point in points):
        raise ValueError(
            "The north turnout branch leaves the fixed board or approaches the door sweep"
        )
    north_end = (
        outer_joint.end_mm
        if north_toe is None
        else anchor_station(reference.tracks["DOWN"], north_toe)
    )
    if north_end < outer_joint.end_mm:
        raise ValueError("The wall-side east junction lies on the removable door span")
    branch_length = lead.length + closure.length
    _verify_moves(operations, inner_station, toe_station, branch_length)

    crossing_number = 1 / tan(inner.heading)
    joint_margin = joint.x - toe.x
    return {
        "inner_join_xy": (inner.x, inner.y),
        "turnout_xy": (toe.x, toe.y),
        "crossing_xy": (crossing.x, crossing.y),
        "crossing_number": crossing_number,
        "branch_radius_mm": BRANCH_RADIUS,
        "tangent_mm": lead.length,
        "rail_mm": branch_length,
        "run_mm": toe.x - inner.x,
        "joint_margin_mm": joint_margin,
        "board_clear_mm": board_clear,
        "door_clear_mm": door_clear,
        "shapes": [
            shape(
                "single-approach",
                "Up to Carlisle · continuous wall-side main via the fitted door insert",
                compact(section_trace(down, former_outer.station_mm, north_end)),
            ),
            shape("turnout", "Single north turnout · inner west feeder", compact(points)),
            shape("withdrawn", "Former XO2 crossover", compact(reference.tracks["XO2"])),
            shape(
                "withdrawn",
                "Former inner east road through the door after the feeder diverges",
                compact(section_trace(up, inner_station, inner_joint.end_mm)),
            ),
        ],
        "checks": [
            check(
                "Single north turnout",
                f"Keep the wall-side Up to Carlisle as the straight main. The inner feeder meets it at "
                f"({toe.x:.1f}, {toe.y:.1f}), {joint_margin:.1f} mm west of the door joint. "
                f"The branch has a {lead.length:.0f} mm tangent and an R{BRANCH_RADIUS:.0f} closure. "
                f"The nominal vee is 1:{crossing_number:.2f} RAM.",
                "pass",
            ),
            check(
                "North turnout stock envelope",
                f"Trial stock on the new branch has at least {board_clear} mm to the fixed-board edge "
                f"and {door_clear} mm to the door sweep.",
                "pass",
            ),
            check(
                "North-board movements and fitted insert",
                "The outer feeder takes the normal road. The inner feeder takes the diverging road. "
                "Both can use the fitted wall-side insert in either direction with the door closed. "
                "Confirm switch and vee details, fouling points and coupled-stock clearance in TrackTemplate.",
            ),
        ],
    }
