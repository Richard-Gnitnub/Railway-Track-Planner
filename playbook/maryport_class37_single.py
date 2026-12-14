"""Nominal singled east approaches for the Maryport Class 37 lift study."""

from dataclasses import dataclass
from itertools import accumulate, pairwise
from math import asin, atan2, ceil, cos, dist, floor, hypot, pi, sin, sqrt

from maryport_class37_scene import (
    CLIFF_TOE_X,
    COACH_BODY_MM,
    COAST_RADIUS,
    COMPACT_TRAIN_MM,
    END_RESERVE_MM,
    LONG_TRAIN_MM,
    SCENE_FROM,
    SCENE_TO,
    STOP_MM,
    coach_band,
    coast_x,
)
from maryport_coastal_shelf import LOWER_RAILHEAD, SECTION_Y, coastal_shelf_option
from maryport_east_lift_connection import check, distance, level_pair, shape
from maryport_se_helix import RADIUS, STATE, XY, Reference, compact, segment_distance_sq
from maryport_se_helix_supports import inside
from maryport_train_elevator import footprint
from maryport_wall_elevators import JOINT_GAP_MM, shelf_gap

from railway_track_planner.geometry import Arc, Curve, Line, Point, Polyline, Pose, angle_delta
from railway_track_planner.maryport_operations import load_operations
from railway_track_planner.operations import find_traversal_path

TRAY_X = 2584.0
TRAY_WIDTH = 45.0
NORTH_TOE = 2850.0
SOUTH_TOE = 300.0
NORTH_JOIN = 1840.0
SOUTH_JOIN = 1360.0
SAMPLE_STEP = 2.0
OUTLINE_TOLERANCE = 0.02
JOINT_STRAIGHT = 2.0


@dataclass(frozen=True)
class EndFit:
    name: str
    main: Arc
    coast: tuple[Arc, Line, Arc]


def accepted_toe(reference: Reference, y: float, *, north: bool) -> Pose:
    a, b = next(
        (a, b) for a, b in pairwise(reference.tracks["UP"]) if a[0] > 1900 and b[1] <= y < a[1]
    )
    fraction = (y - a[1]) / (b[1] - a[1])
    x = a[0] + (b[0] - a[0]) * fraction
    bearing = atan2(b[1] - a[1], b[0] - a[0])
    return Pose(Point(x, y), bearing if north else angle_delta(bearing + pi, 0))


def coast_pose(y: float, *, southbound: bool) -> Pose:
    offset = y - SECTION_Y
    heading = atan2(sqrt(COAST_RADIUS**2 - offset**2), offset)
    if southbound:
        heading = angle_delta(heading + pi, 0)
    return Pose(Point(coast_x(y), y), heading)


def fit_end(reference: Reference, *, north: bool) -> EndFit:
    side = -1 if north else 1
    toe = accepted_toe(reference, NORTH_TOE if north else SOUTH_TOE, north=north)
    target = coast_pose(NORTH_JOIN if north else SOUTH_JOIN, southbound=north)

    # The hidden lead is one arc from the frozen chord to the vertical tray axis.
    radius = (TRAY_X - toe.x) / (1 - side * sin(toe.heading))
    angle = side * (side * pi / 2 - toe.heading)
    main = Arc(toe, radius * angle, side / radius)
    if radius < RADIUS or abs(main.end.x - TRAY_X) > 1e-7:
        raise ValueError("The singled lift lead lost its tangent to the tray")

    # The scenic lead fits the inside common tangent between the opposing arcs.
    first_centre = Point(
        toe.x - side * RADIUS * sin(toe.heading), toe.y + side * RADIUS * cos(toe.heading)
    )
    second_centre = Point(
        target.x + side * RADIUS * sin(target.heading),
        target.y - side * RADIUS * cos(target.heading),
    )
    dx, dy = second_centre.x - first_centre.x, second_centre.y - first_centre.y
    separation = hypot(dx, dy)
    bearing = atan2(dy, dx) + side * asin(2 * RADIUS / separation)
    straight = sqrt(separation**2 - (2 * RADIUS) ** 2)
    if straight < COACH_BODY_MM:
        raise ValueError("The scenic lead lost its straight between opposed bends")
    entry = Arc(toe, RADIUS * side * (bearing - toe.heading), side / RADIUS)
    tangent = Line(entry.end, straight)
    exit_arc = Arc(tangent.end, RADIUS * side * (bearing - target.heading), -side / RADIUS)
    if (
        exit_arc.end.point.distance_to(target.point) > 1e-6
        or abs(angle_delta(exit_arc.end.heading, target.heading)) > 1e-8
    ):
        raise ValueError("The scenic lead lost its tangent to the coastal arc")
    return EndFit("North" if north else "South", main, (entry, tangent, exit_arc))


def sampled(pieces: tuple[Curve, ...]) -> list[XY]:
    return [
        (point.x, point.y)
        for index, part in enumerate(pieces)
        for point in part.sample(SAMPLE_STEP)[bool(index) :]
    ]


def reject_route_crossing(end: EndFit) -> None:
    # The two branches split from one common toe towards the coast and the wall.
    # On these monotone leads a sign test on their sampled, piecewise-linear traces
    # checks for crossing, while the separate envelope checks cover clearances.
    hidden = sampled((end.main,))
    scenic = sampled(end.coast)
    if end.name == "North":
        hidden.reverse()
        scenic.reverse()
    stations = {y for _, y in scenic} | {y for _, y in hidden}
    start = max(scenic[0][1], hidden[0][1])
    stop = min(scenic[-1][1], hidden[-1][1])

    def x_at(path: list[XY], y: float) -> float:
        a, b = next((a, b) for a, b in pairwise(path) if a[1] <= y <= b[1])
        return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])

    if any(x_at(scenic, y) > x_at(hidden, y) + 1e-5 for y in stations if start < y < stop):
        raise ValueError("The singled lift and coastal roads cross after their common toe")


def section_trace(curve: Polyline, start: float, end: float) -> list[XY]:
    """Slice the fixed sampled route at exact host chainages, without redrawing it."""
    stations = [0.0, *accumulate(a.distance_to(b) for a, b in pairwise(curve.points))]
    a, b = curve.pose_at(start).point, curve.pose_at(end).point
    vertices = [(p.x, p.y) for p, s in zip(curve.points, stations, strict=True) if start < s < end]
    return [(a.x, a.y), *vertices, (b.x, b.y)]


def anchor_station(points: list[XY], anchor: Point) -> float:
    """Recover the chainage of a fitted toe on its unchanged accepted chord."""
    target = (anchor.x, anchor.y)
    chords = list(pairwise(points))
    index = min(range(len(chords)), key=lambda i: segment_distance_sq(target, *chords[i]))
    if segment_distance_sq(target, *chords[index]) > 1e-8:
        raise ValueError("The singled approach toe moved off the accepted Up")
    return sum(dist(a, b) for a, b in chords[:index]) + dist(chords[index][0], target)


def singled_sections(reference: Reference, north: EndFit, south: EndFit) -> list[dict]:
    """Overlay the single Up from XO2 and XO1 and withdraw the eastward Down normals."""
    operations = load_operations(STATE)
    turnouts = {turnout.id: turnout for turnout in operations.turnouts}
    routes = {
        route.id: route.curves[0]
        for element in operations.layout.elements
        for route in element.routes
    }
    up, down = routes["UP.route"], routes["DOWN.route"]
    if not isinstance(up, Polyline) or not isinstance(down, Polyline):
        raise ValueError("The singled overlay needs the accepted sampled main lines")
    north_up, south_up = (turnouts[key].station_mm for key in ("XO2-UP", "XO1-UP"))
    north_down, south_down = (turnouts[key].station_mm for key in ("XO2-DOWN", "XO1-DOWN"))
    north_anchor = anchor_station(reference.tracks["UP"], north.main.start.point)
    south_anchor = anchor_station(reference.tracks["UP"], south.main.start.point)
    xo3 = turnouts["XO3-UP"].station_mm
    if not north_up < north_anchor < south_anchor < xo3 < south_up or not south_down < north_down:
        raise ValueError(
            "Both local single roads must run east from their crossover toes and retain XO3"
        )

    # Down is out of the candidate through graph on the east legs of both
    # crossovers, including the route's chainage wrap and the old Down insert.
    sections = [
        section
        for section in operations.sections
        if section.route != "DOWN.route"
        or (south_down - 1e-6 <= section.start_mm and section.end_mm <= north_down + 1e-6)
    ]
    ports = {port for section in sections for port in (section.entry, section.exit)}
    if {"XO1-DOWN.normal", "XO2-DOWN.normal", "NE-DOWN.east.deck"} & ports:
        raise ValueError("An eastward Down through leg is still available in the singled option")
    traversals = [section.traversal() for section in sections]
    pairs = (
        ("T2.common", "NE-UP.east.deck", "XO2.route"),
        ("T1.common", "XO3-UP.normal", "XO1.route"),
    )
    for a, b, expected in pairs:
        for entry, exit_ in ((a, b), (b, a)):
            route = find_traversal_path(traversals, operations.connections, ports, entry, exit_)
            if route is None or expected not in {step.route for step in route.steps}:
                raise ValueError("A crossover no longer feeds the retained single Up")

    north_approach = compact(section_trace(up, north_up, north_anchor))
    south_approach = compact(section_trace(up, south_anchor, south_up))
    eastern_down = (
        section_trace(down, north_down, down.length) + section_trace(down, 0, south_down)[1:]
    )
    return [
        shape(
            "single-approach",
            "North board single Up from XO2, over the existing door insert",
            north_approach,
        ),
        shape("single-approach", "South board single Up from XO1, retaining XO3", south_approach),
        shape(
            "withdrawn",
            "Eastern Down through alignment switched out at the two crossovers",
            compact(eastern_down),
        ),
        shape(
            "turnout",
            "Existing XO2 links the north approaches into the single Up",
            compact(reference.tracks["XO2"]),
        ),
        shape(
            "turnout",
            "Existing XO1 links the south approaches into the single Up",
            compact(reference.tracks["XO1"]),
        ),
    ]


def single_option(reference: Reference) -> dict:
    north = fit_end(reference, north=True)
    south = fit_end(reference, north=False)
    reject_route_crossing(north)
    reject_route_crossing(south)
    approaches = singled_sections(reference, north, south)

    lower_y = ceil(south.main.end.y + JOINT_STRAIGHT)
    upper_y = floor(north.main.end.y - JOINT_STRAIGHT)
    raw = upper_y - lower_y
    usable = raw - 2 * END_RESERVE_MM
    compact_spare = usable - COMPACT_TRAIN_MM - STOP_MM
    long_spare = usable - LONG_TRAIN_MM - STOP_MM
    tray = footprint(TRAY_X, TRAY_WIDTH, lower_y, upper_y)
    north_fixed = Line(north.main.end, north.main.end.y - upper_y - JOINT_GAP_MM)
    south_fixed = Line(south.main.end, lower_y - south.main.end.y - JOINT_GAP_MM)
    approach_traces = [
        sampled((north.main, north_fixed)),
        sampled((south.main, south_fixed)),
    ]

    coast_start = coast_pose(SOUTH_JOIN, southbound=False)
    coast_end = coast_pose(NORTH_JOIN, southbound=False)
    length_along_coast = COAST_RADIUS * angle_delta(coast_start.heading, coast_end.heading)
    coast_arc = Arc(coast_start, length_along_coast, -1 / COAST_RADIUS)
    coastal_trace = sampled(south.coast) + sampled((coast_arc,))[1:] + sampled(north.coast)[-2::-1]
    running_trace = [*coastal_trace, *approach_traces[0], *approach_traces[1]]
    board = compact(reference.features["FIXED-BOARD"], OUTLINE_TOLERANCE)
    door = compact(reference.features["NE-DOOR-SWING"], OUTLINE_TOLERANCE)
    band = coach_band(RADIUS)
    budget = band + SAMPLE_STEP / 2 + OUTLINE_TOLERANCE
    edge_clear = min(distance(p, board) for p in running_trace) - budget
    door_clear = min(distance(p, door) for p in running_trace) - budget
    # Euclidean clearance to the clipped deck rectangle includes its corner
    # at the closer north end rather than testing only lateral offset at a dock.
    tray_clear = (
        min(
            hypot(max(tray.west - x, 0, x - tray.east), max(tray.south - y, 0, y - tray.north))
            for x, y in coastal_trace
        )
        - budget
    )
    other_track = compact(reference.tracks["HEADSHUNT"], OUTLINE_TOLERANCE)
    headshunt_clear = min(distance(p, other_track) for p in running_trace) - budget - band
    reserved = footprint(2692.5, 65, lower_y, upper_y)
    if min(
        edge_clear,
        door_clear,
        tray_clear,
        headshunt_clear,
        long_spare,
        shelf_gap(tray, board),
        shelf_gap(reserved, board),
    ) <= 0 or not all(inside(p, board) for p in running_trace):
        raise ValueError(
            "The singled fit lost its Class 37 trial clearance. "
            f"Board {edge_clear:.2f}, door {door_clear:.2f}, tray {tray_clear:.2f}, "
            f"headshunt {headshunt_clear:.2f}, long train {long_spare:.2f}."
        )

    option = coastal_shelf_option(reference, single=True)
    return {
        **option,
        "id": "east-class37-single",
        "title": "Class 37 + 3 Mk3s · singled approaches",
        "status": "conditional",
        "summary": (
            "Single the north board directly east of XO2 and the south board directly east of XO1. "
            "The retained Up feeds one coastal road and one hidden moving road. "
            "The revised lift axis sits 14 mm nearer the wall. Withdraw the old eastern Down through route."
        ),
        "shapes": [
            *(part for part in option["shapes"] if part["kind"] == "shelf-extension"),
            *approaches,
            shape(
                "cliff",
                "Central cliff face with portal treatments at both ends",
                [(CLIFF_TOE_X, SCENE_FROM), (CLIFF_TOE_X, SCENE_TO)],
            ),
            shape(
                "coastal-rail",
                "Single sea-wall route between the two plain junctions",
                compact(coastal_trace),
            ),
            *(
                shape(
                    "approach",
                    f"{end.name} wallward lead from accepted Up",
                    compact(trace),
                )
                for end, trace in zip((north, south), approach_traces, strict=True)
            ),
            shape("guide", "Wall-side support reservation", reserved.polygon, True),
            shape("deck", "One straight moving track", tray.polygon, True),
            shape("rail", "Single lift rail", [(TRAY_X, lower_y), (TRAY_X, upper_y)]),
        ],
        "checks": [
            check(
                "Lift capacity",
                f"{raw:,} mm raw × {TRAY_WIDTH:.0f} mm deck at x = {TRAY_X:.0f}. "
                f"{usable:,} mm usable after {END_RESERVE_MM} mm each end. "
                f"The {LONG_TRAIN_MM:,} mm long trial leaves {long_spare:.0f} mm after the stop allowance. "
                f"The compact trial leaves {compact_spare:.0f} mm.",
                "pass",
            ),
            check(
                "Shelf and stock screen",
                f"With a {band} mm half-envelope, at least {floor(edge_clear)} mm to the fixed board outline, "
                f"{floor(tray_clear)} mm to the moving deck envelope and {floor(door_clear)} mm to the door sweep. "
                f"The headshunt clears by {floor(headshunt_clear)} mm using both stock allowances.",
                "pass",
            ),
            check(
                "Single junctions and tangent fit",
                "New nominal Y routes start tangent to the accepted Up at x = "
                f"{north.main.start.x:.1f}, y = {NORTH_TOE:.0f} north and "
                f"x = {south.main.start.x:.1f}, y = {SOUTH_TOE:.0f} south. "
                f"The hidden leads use R{1 / abs(north.main.curvature_at(0)):.0f} and R{1 / abs(south.main.curvature_at(0)):.0f}. "
                f"The scenic R600 reverse bends have {north.coast[1].length:.0f} and "
                f"{south.coast[1].length:.0f} mm separating straights.",
                "pass",
            ),
            check(
                "Singling on both boards",
                "The single through road begins at the eastward Up leg of XO2 north and XO1 south. "
                "Both convergences work in either direction with the eastern Down through route switched out. "
                "Retain XO3 and the fitted Up door insert.",
                "pass",
            ),
            check(
                "Withdrawn Down",
                "The dashed route marks the eastward Down through alignment out of service after each crossover. "
                "The marks at the crossover toes define routing limits. Set the physical rail ends clear "
                "of the crossings and prove the fouling clearances in detailed design.",
            ),
            check(
                "Working and scenery",
                "Reserve one train at a time through both single approaches. Protect the lift track when the tray is absent. "
                "Hold the coast route while the raised lift is occupied until stock passing is checked. "
                "Use a removable cliff cap for recovery. Check stock at turnout fouling points, "
                "final blades and crossings, supports and masking before detailed track work.",
            ),
            check(
                "Lower dock",
                "The approximately 400 mm rise is reserved. Lower staging roads and recovery have yet to be aligned.",
            ),
        ],
        "levels": level_pair(0, "Single upper lift road", LOWER_RAILHEAD, "Lower staging trial"),
        "levelNote": (
            "One moving road clears the coastal line in plan. The upper coast can remain available while the lift is down "
            "with the approaches protected and the coastal route selected."
        ),
        "detailViews": [
            {"id": "north-board", "label": "North board · XO2", "bounds": [330, 2700, 1450, 3340]},
            {
                "id": "south-board",
                "label": "South board · XO1 and XO3",
                "bounds": [330, 150, 1635, 595],
            },
            {"id": "north", "label": "North approach", "bounds": [2215, 2130, 2775, 2895]},
            {"id": "south", "label": "South approach", "bounds": [1950, 200, 2775, 1125]},
        ],
        "section": {
            **option["section"],
            "lift_x_mm": [TRAY_X],
        },
        "trainFit": {"train_mm": LONG_TRAIN_MM, "usable_mm": usable, "stop_mm": STOP_MM},
    }
