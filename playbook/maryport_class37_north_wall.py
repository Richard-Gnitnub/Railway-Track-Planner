"""Fit a straight Class 37 tray to the singled wall-side north road."""

from math import cos, floor, hypot, pi, radians, sin

from maryport_class37_double import fixed_east_pose, opposed_curves, stock_clearance
from maryport_class37_north_connection import north_wall_connection
from maryport_class37_scene import (
    COACH_BODY_MM,
    COAST_RADIUS,
    COMPACT_TRAIN_MM,
    END_RESERVE_MM,
    LONG_TRAIN_MM,
    STOP_MM,
    coach_band,
)
from maryport_class37_single import (
    OUTLINE_TOLERANCE,
    SAMPLE_STEP,
    SOUTH_JOIN,
    TRAY_WIDTH,
    EndFit,
    anchor_station,
    coast_pose,
    fit_end,
    reject_route_crossing,
    sampled,
    section_trace,
    single_option,
)
from maryport_coastal_shelf import SECTION_Y
from maryport_east_lift_connection import check, shape
from maryport_se_helix import RADIUS, STATE, XY, Reference, compact
from maryport_se_helix_supports import inside, separation
from maryport_train_elevator import footprint
from maryport_wall_elevators import JOINT_GAP_MM, shelf_gap

from railway_track_planner.geometry import Arc, Line, Point, Pose, angle_delta
from railway_track_planner.maryport_operations import load_operations

NORTH_TOE_MM = 2890
NORTH_COAST_JOIN_MM = 1810
TRAY_LENGTH_MM = 1330
TRAY_SKEW_DEG = 1.95
SOUTH_JOINT_MM = 2


def north_hidden_arc(toe: Pose, south: Pose) -> Arc:
    """End the clockwise lead on the line tangent to the trimmed south arc."""
    heading = south.heading - pi
    east, north = cos(south.heading), sin(south.heading)
    dx, dy = toe.x - south.x, toe.y - south.y
    arc_dx = sin(toe.heading) - sin(heading)
    arc_dy = cos(heading) - cos(toe.heading)
    radius = -(dx * north - dy * east) / (arc_dx * north - arc_dy * east)
    sweep = angle_delta(toe.heading, heading)
    if radius < RADIUS or sweep <= 0:
        raise ValueError("The north hidden lead no longer fits the skew tray at R600 or larger")
    return Arc(toe, radius * sweep, -1 / radius)


def eastern_withdrawals(reference: Reference, north: Point, south: Point) -> list[dict]:
    """Extend the retired alignments from the north insert around the east shelf."""
    operations = load_operations(STATE)
    routes = {
        route.id: route.curves[0]
        for element in operations.layout.elements
        for route in element.routes
    }
    up, down = routes["UP.route"], routes["DOWN.route"]
    inner_joint = next(span for span in operations.lift_out_spans if span.route == "UP.route")
    xo1_down = next(turnout for turnout in operations.turnouts if turnout.id == "XO1-DOWN")
    north_station = anchor_station(reference.tracks["DOWN"], north)
    south_station = anchor_station(reference.tracks["UP"], south)
    if not inner_joint.end_mm < south_station or not north_station < down.length:
        raise ValueError("The withdrawn east routes no longer match the candidate single road")
    return [
        shape(
            "withdrawn",
            "Former inner east route beyond the unused inner door insert",
            compact(section_trace(up, inner_joint.end_mm, south_station)),
        ),
        shape(
            "withdrawn",
            "Former outer east route beyond the new north Y, unavailable through to XO1",
            compact(
                section_trace(down, north_station, down.length)
                + section_trace(down, 0, xo1_down.station_mm)[1:]
            ),
        ),
    ]


def north_wall_option(reference: Reference) -> dict:
    option = single_option(reference)
    south = fit_end(reference, north=False)
    south_curvature = south.main.curvature_at(0)
    south_trim = Arc(
        south.main.start,
        south.main.length - radians(TRAY_SKEW_DEG) / south_curvature,
        south_curvature,
    )
    origin = south_trim.end
    east, north = cos(origin.heading), sin(origin.heading)
    toe = fixed_east_pose(reference.tracks["DOWN"], NORTH_TOE_MM, northbound=False)
    connection = north_wall_connection(reference, north_toe=toe.point)
    north_hidden = north_hidden_arc(toe, origin)
    north_coast = opposed_curves(
        toe, coast_pose(NORTH_COAST_JOIN_MM, southbound=True), -1, COACH_BODY_MM
    )
    reject_route_crossing(EndFit("North", north_hidden, north_coast))

    def axis(along: float, across: float = 0) -> XY:
        return origin.x + along * east - across * north, origin.y + along * north + across * east

    tray_end = SOUTH_JOINT_MM + TRAY_LENGTH_MM
    south_joint, north_joint = axis(SOUTH_JOINT_MM), axis(tray_end)
    north_station = (north_hidden.end.x - origin.x) * east + (north_hidden.end.y - origin.y) * north
    if (
        north_hidden.end.point.distance_to(Point(*axis(north_station))) > 1e-6
        or abs(angle_delta(north_hidden.end.heading, origin.heading + pi)) > 1e-8
    ):
        raise ValueError("The north hidden lead misses the straight deck tangent")
    if min(SOUTH_JOINT_MM, north_station - tray_end) <= JOINT_GAP_MM:
        raise ValueError("The available straight is shorter than the skew tray and its dock gaps")
    south_pad = Line(origin, SOUTH_JOINT_MM - JOINT_GAP_MM)
    north_pad = Line(north_hidden.end, north_station - tray_end - JOINT_GAP_MM)

    north_trace = sampled((north_hidden, north_pad))
    south_trace = sampled((south_trim, south_pad))
    coast_start = coast_pose(SOUTH_JOIN, southbound=False)
    coast_end = coast_pose(NORTH_COAST_JOIN_MM, southbound=False)
    coast_arc = Arc(
        coast_start,
        COAST_RADIUS * angle_delta(coast_start.heading, coast_end.heading),
        -1 / COAST_RADIUS,
    )
    coast_trace = sampled(south.coast) + sampled((coast_arc,))[1:] + sampled(north_coast)[-2::-1]
    running = [*north_trace, *south_trace, *coast_trace, south_joint, north_joint]
    half_tray = TRAY_WIDTH / 2
    deck = [
        axis(along, across)
        for along, across in (
            (SOUTH_JOINT_MM, -half_tray),
            (SOUTH_JOINT_MM, half_tray),
            (tray_end, half_tray),
            (tray_end, -half_tray),
        )
    ]
    guide = footprint(2692.5, 65, south_joint[1], north_joint[1])
    board = compact(reference.features["FIXED-BOARD"], OUTLINE_TOLERANCE)
    door = compact(reference.features["NE-DOOR-SWING"], OUTLINE_TOLERANCE)
    stock = coach_band(RADIUS)
    budget = stock + SAMPLE_STEP / 2 + OUTLINE_TOLERANCE

    def distance_to_deck(point: XY) -> float:
        dx, dy = point[0] - origin.x, point[1] - origin.y
        along, across = dx * east + dy * north, -dx * north + dy * east
        return hypot(
            max(SOUTH_JOINT_MM - along, 0, along - tray_end), max(abs(across) - half_tray, 0)
        )

    edge_clear, door_clear = (stock_clearance(running, outline) for outline in (board, door))
    tray_clear = min(distance_to_deck(point) for point in coast_trace) - budget
    headshunt = compact(reference.tracks["HEADSHUNT"], OUTLINE_TOLERANCE)
    headshunt_clear = stock_clearance(running, headshunt) - stock
    guide_clear = separation(deck, [*guide.polygon, guide.polygon[0]])
    usable = TRAY_LENGTH_MM - 2 * END_RESERVE_MM
    if min(
        edge_clear, door_clear, tray_clear, headshunt_clear, guide_clear, shelf_gap(guide, board)
    ) <= 0 or not all(inside(point, board) for point in (*running, *deck)):
        raise ValueError(
            f"North wall fit lost trial clearance: board {edge_clear:.2f}, door {door_clear:.2f}, "
            f"tray {tray_clear:.2f}, headshunt {headshunt_clear:.2f}, guide {guide_clear:.2f}."
        )

    return {
        **option,
        "id": "east-class37-north-wall",
        "title": "Class 37 + 3 Mk3s · north wall-side single",
        "summary": (
            "Replace XO2 with one turnout. The wall-side Up to Carlisle is the straight road through the door "
            "insert, and the inner road joins through the diverging leg. Keep the previous south-board route. "
            "At the east shelf the line splits into the coast and a straight concealed lift angled 1.95° in plan."
        ),
        "shapes": [
            *(
                part
                for part in option["shapes"]
                if part["kind"] in ("shelf-extension", "cliff")
                or part["label"].startswith(("South board single Up", "Existing XO1"))
            ),
            *connection["shapes"],
            *eastern_withdrawals(reference, toe.point, south.main.start.point),
            shape("coastal-rail", "Single coastal road between the end Ys", compact(coast_trace)),
            shape("approach", "North hidden lead from the wall-side Y", compact(north_trace)),
            shape("approach", "South hidden lead, retained to the skew dock", compact(south_trace)),
            shape("guide", "Wall-side support reservation", guide.polygon, True),
            shape("deck", "Straight skewed moving deck", deck, True),
            shape("rail", "Single moving road", [south_joint, north_joint]),
        ],
        "checks": [
            check(
                "Lift capacity",
                f"Straight deck {TRAY_LENGTH_MM:,} × {TRAY_WIDTH:.0f} mm. "
                f"{usable:,} mm usable after {END_RESERVE_MM} mm each end. "
                f"The {LONG_TRAIN_MM:,} mm trial leaves {usable - LONG_TRAIN_MM - STOP_MM:.0f} mm "
                f"after a {STOP_MM} mm stop allowance. The {COMPACT_TRAIN_MM:,} mm trial leaves "
                f"{usable - COMPACT_TRAIN_MM - STOP_MM:.0f} mm.",
                "pass",
            ),
            check(
                "Shelf and stock screen",
                f"With the {stock} mm half-envelope, clearances in plan are at least {floor(edge_clear)} mm "
                f"to the fixed board, {tray_clear:.1f} mm from coastal stock to the empty deck, "
                f"{floor(door_clear)} mm to the door sweep on the new east leads and "
                f"{floor(headshunt_clear)} mm to the headshunt using both stock allowances.",
                "pass",
            ),
            *connection["checks"],
            check(
                "North Y and south-board continuity",
                f"The north Y starts at ({toe.x:.1f}, {toe.y:.0f}) on the accepted wall-side rail "
                f"(R13 file label Down). Its hidden arc is R{1 / abs(north_hidden.curvature_at(0)):.0f}. "
                f"The coast runs between opposing R600 arcs through a {north_coast[1].length:.0f} mm straight. "
                "The south board, XO1, XO3 and the south Y stay as in the singled study. Only the last "
                f"{south.main.length - south_trim.length:.0f} mm of the south lift lead is trimmed on the east wall.",
                "pass",
            ),
            check(
                "Withdrawn roads",
                "The dashed alignments define proposed routing limits. Confirm physical rail ends, turnout blades "
                "and fouling clearances at detailed design.",
            ),
            *(
                row
                for row in option["checks"]
                if row["label"] in ("Working and scenery", "Lower dock")
            ),
        ],
        "detailViews": [
            {
                "id": "north-board",
                "label": "North board · single turnout and door insert",
                "bounds": [485, 2710, 2390, 3340],
            },
            *(view for view in option["detailViews"] if view["id"] in ("south-board", "south")),
            {
                "id": "north",
                "label": "North approach and lifting joint",
                "bounds": [2215, 2110, 2785, 2950],
            },
        ],
        "section": {
            **option["section"],
            "lift_x_mm": [axis((SECTION_Y - origin.y) / north)[0]],
            "stock_half_mm": stock,
        },
        "trainFit": {"train_mm": LONG_TRAIN_MM, "usable_mm": usable, "stop_mm": STOP_MM},
    }
