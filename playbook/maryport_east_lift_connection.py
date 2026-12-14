"""Screen rail connections from fixed Maryport R13 to the east-wall lift."""

from itertools import pairwise
from math import ceil, cos, floor, pi, sin, sqrt

from maryport_se_helix import (
    EASING,
    GRADE,
    RADIUS,
    STAGE_ALLOWANCE,
    STATE,
    STOCK_HALF,
    TRAIN,
    XY,
    Reference,
    compact,
    extend,
    pt,
    segment_distance_sq,
)
from maryport_se_helix_supports import inside
from maryport_train_elevator import DEFAULTS, END_RESERVE, LEVELS, door_gap, footprint
from maryport_wall_elevators import CASES, JOINT_GAP_MM, opening_reach, shelf_gap, wall_lift

from railway_track_planner.geometry import Arc, Curve, Point, Polyline
from railway_track_planner.maryport_operations import load_operations

UP_X = 2570.0
DOWN_X = 2622.5
TRAY_SOUTH = 1075.0
TRAY_LENGTH = 1240
TRAY_WIDTH = 45
LOWER_DECK_HALF = 60
LOWER_LEVEL = LEVELS["lower_mm"]
REACH_LIMIT = 350
CHECK_STEP = 3
TRIAL_TOLERANCE = 0.02


def check(label: str, value: str, result: str = "review") -> dict:
    return {"label": label, "value": value, "result": result}


def shape(kind: str, label: str, points: list[XY], closed: bool = False) -> dict:
    return {"kind": kind, "label": label, "points": points, "closed": closed}


def level_pair(upper: int, upper_label: str, lower: int, lower_label: str) -> list[dict]:
    return [
        {"label": upper_label, "railhead_mm": upper},
        {"label": lower_label, "railhead_mm": lower},
    ]


def accepted_tangent(points: list[XY], x_mm: float) -> tuple[int, XY, XY]:
    return next(
        (i, a, b)
        for i, (a, b) in enumerate(pairwise(points))
        if a[0] == b[0] == x_mm and a[1] - b[1] > TRAY_LENGTH
    )


def distance(point: XY, outline: list[XY]) -> float:
    return sqrt(min(segment_distance_sq(point, a, b) for a, b in pairwise(outline)))


def lower_shadow(points: list[XY], south_index: int) -> tuple[list[XY], list[XY]]:
    # Start on the south end of the same tangent, one millimetre across the trial joint.
    tail = [Point(*point) for point in points[south_index:]]
    route = Polyline((Point(UP_X, TRAY_SOUTH - JOINT_GAP_MM), *tail))
    intervals = ceil(TRAY_LENGTH / CHECK_STEP)
    poses = [route.pose_at(TRAY_LENGTH * i / intervals) for i in range(intervals + 1)]
    positions = [(pose.point.x, pose.point.y) for pose in poses]
    edges = [
        [
            (pose.x - offset * sin(pose.heading), pose.y + offset * cos(pose.heading))
            for pose in poses
        ]
        for offset in (LOWER_DECK_HALF, -LOWER_DECK_HALF)
    ]
    return positions, [*compact(edges[0], 0.15), *reversed(compact(edges[1], 0.15))]


def inline_connection(reference: Reference) -> dict:
    up = reference.tracks["UP"]
    index, north, south = accepted_tangent(up, UP_X)
    accepted_tangent(reference.tracks["DOWN"], DOWN_X)
    tray_north = TRAY_SOUTH + TRAY_LENGTH
    tangent_ends = TRAY_SOUTH - south[1], north[1] - tray_north
    tray = footprint(UP_X, TRAY_WIDTH, TRAY_SOUTH, tray_north)
    if min(tangent_ends) <= JOINT_GAP_MM:
        raise ValueError("The trial Up lift joints must fit inside the accepted tangent")

    stage, stage_edge = lower_shadow(up, index + 1)
    board, fascia, door = (
        reference.features[key] for key in ("FIXED-BOARD", "FASCIA", "NE-DOOR-SWING")
    )
    error = CHECK_STEP / 2 + TRIAL_TOLERANCE
    board_line, fascia_line, door_line = (
        compact(outline, TRIAL_TOLERANCE) for outline in (board, fascia, door)
    )
    stage_board = min(distance(point, board_line) for point in stage) - LOWER_DECK_HALF - error
    stage_door = min(distance(point, door_line) for point in stage) - LOWER_DECK_HALF - error
    plan_shelf = min(shelf_gap(tray, board), stage_board)
    plan_door = min(door_gap(tray.polygon, door), stage_door)
    stage_reach = max(distance(point, fascia_line) for point in stage) + STOCK_HALF + error
    tray_reach = opening_reach(UP_X, TRAY_SOUTH, tray_north, fascia) + STOCK_HALF
    down_margin = DOWN_X - UP_X - TRAY_WIDTH / 2 - STOCK_HALF
    room_under_shelf = abs(LOWER_LEVEL) - DEFAULTS["board_mm"]
    usable = TRAY_LENGTH - 2 * END_RESERVE
    spare = usable - TRAIN - STAGE_ALLOWANCE
    if (
        not inside(stage[0], board)
        or min(plan_shelf, plan_door, down_margin, spare) <= 0
        or max(stage_reach, tray_reach) > REACH_LIMIT
    ):
        raise ValueError("The in-line trial no longer meets its nominal plan or consist checks")

    return {
        "id": "east-inline-up",
        "title": "East Up main · in-line lift",
        "family": "connection",
        "wall": "East",
        "status": "conditional",
        "summary": (
            "Put the moving rail on the existing Up tangent at the top dock. At the lower dock "
            "the train continues south onto a separate road beneath the existing curve. "
            "This replaces the offset lift proposal and needs two joints in the Up rail."
        ),
        "checks": [
            check(
                "R13 rail alignment",
                f"Exactly the Up main at x = {UP_X:.0f} mm. "
                f"Trial joints at y = {TRAY_SOUTH:.0f} and {tray_north:.0f} mm.",
                "pass",
            ),
            check(
                "Tray and fixed lower berth",
                f"{usable:,.0f} mm usable on each. "
                f"{spare:.1f} mm spare after the reference train and {STAGE_ALLOWANCE:.0f} mm stop allowance.",
                "pass",
            ),
            check(
                "Protected viewing well",
                f"0 mm intrusion. Closest trial edge at least {floor(plan_shelf)} mm inside the fixed shelf outline, "
                f"and at least {floor(plan_door)} mm from the door sweep.",
                "pass",
            ),
            check(
                "Lower clearance and recovery",
                f"{room_under_shelf:.0f} mm below trial R13 underside. "
                f"Reach to far side of stock ≤ {ceil(max(stage_reach, tray_reach))} mm in plan versus {REACH_LIMIT} mm.",
                "pass",
            ),
            check(
                "Adjacent Down main",
                f"The {TRAY_WIDTH} mm trial tray leaves only {down_margin:.1f} mm to the Down stock envelope. "
                "Hold Down clear during lift operation until detail and protection are proven.",
            ),
            check(
                "Structure and operation",
                "Install an aperture and two indexed rail joints in the Up main. "
                "Recover stock in place. Confirm supports, guides, stiffness, aperture and dock protection first.",
            ),
        ],
        "shapes": [
            shape(
                "staging", "120 mm lower berth below the accepted south Up curve", stage_edge, True
            ),
            shape(
                "deck", "45 mm tray following the accepted Up main when docked", tray.polygon, True
            ),
            shape("rail", "Lower shadow rail at −415 mm", compact(stage)),
            shape("rail", "Moving Up rail", [(UP_X, TRAY_SOUTH), (UP_X, tray_north)]),
        ],
        "levels": level_pair(0, "Up main", LOWER_LEVEL, "Lower road"),
        "levelNote": "Load from the north on the Up main. At the lower dock continue south. "
        "Protect both Up ends before moving the tray and hold the adjacent Down clear during transfer.",
    }


def short_ramp(reference: Reference) -> dict:
    offset = next(case for case in CASES if case.id == "east-short-lift")
    offset_trial = wall_lift(offset, reference)
    drop = abs(LEVELS["upper_mm"])
    minimum_run = drop / GRADE + EASING
    wall_length = max(point[1] for point in reference.features["ROOM"])
    wall_drop = (wall_length - EASING) * GRADE
    _, north, _ = accepted_tangent(reference.tracks["UP"], UP_X)
    shift = UP_X - offset.x
    tangent = 260
    low, high = 0.0, pi / 2
    for _ in range(50):
        theta = (low + high) / 2
        if 2 * RADIUS * (1 - cos(theta)) + tangent * sin(theta) < shift:
            low = theta
        else:
            high = theta
    route: list[Curve] = [Arc(pt(*north, -pi / 2), RADIUS * theta, -1 / RADIUS)]
    extend(route, tangent)
    extend(route, RADIUS * theta, RADIUS)
    dock_y = offset.south + offset.berth_length + JOINT_GAP_MM
    extend(route, route[-1].end.y - dock_y)
    run = sum(curve.length for curve in route)
    points = [(point.x, point.y) for curve in route for point in curve.sample(5)]
    board = compact(reference.features["FIXED-BOARD"], TRIAL_TOLERANCE)
    cover = (
        min(distance(point, board) for point in points) - LOWER_DECK_HALF - 2.5 - TRIAL_TOLERANCE
    )
    if abs(route[-1].end.x - offset.x) > 1e-6 or not inside(points[0], board) or cover <= 0:
        raise ValueError(
            "Expected the direct east-wall ramp to align and stay within the shelf in plan"
        )
    if minimum_run <= wall_length or (run - EASING) * GRADE >= drop:
        raise ValueError("The direct east-wall gradient must remain a blocked trial")
    return {
        "id": "east-offset-ramp",
        "title": "East wall · direct ramp to the offset lift",
        "family": "connection",
        "wall": "East",
        "status": "fails",
        "summary": "A direct descent from the Up main along the east wall cannot reach the unchanged offset lift in the available length.",
        "checks": [
            check(
                "Direct route in plan",
                f"{run:.1f} mm with two R{RADIUS:.0f} curves and a {tangent} mm straight. "
                f"Projected deck edge ≥ {floor(cover)} mm inside the shelf outline. The toe is a trial datum.",
                "pass",
            ),
            check(
                "Rise and grade",
                f"This length falls only {(run - EASING) * GRADE:.1f} mm at 2%. A {drop} mm drop needs "
                f"{minimum_run / 1000:.2f} m including two {EASING:.0f} mm transitions.",
                "fail",
            ),
            check(
                "East wall length",
                f"The entire {wall_length / 1000:.2f} m wall could give at most {wall_drop:.1f} mm of drop before turnout, curve and door constraints.",
                "fail",
            ),
            check(
                "Underside at entry",
                "A rail below the fixed shelf needs 115 mm of drop under the 40 + 70 + 5 mm trial. A level connection would require a new opening.",
                "fail",
            ),
        ],
        "shapes": [
            *offset_trial["shapes"],
            shape("approach", "Failed graded route to the fixed upper road", compact(points)),
        ],
        "levels": level_pair(0, "R13 Up", LEVELS["upper_mm"], "Offset lift upper dock"),
        "levelNote": "The dashed route shows the rejected approach in plan. No turnout is fitted in R13.",
    }


def existing_insert(reference: Reference) -> dict:
    operations = load_operations(STATE)
    routes = {route.id: route for element in operations.layout.elements for route in element.routes}
    checks = []
    shapes = [
        shape(
            "envelope",
            "Accepted removable doorway deck",
            compact(reference.features["NE-LIFT-OUT"]),
            True,
        )
    ]
    required = TRAIN + STAGE_ALLOWANCE
    for span in operations.lift_out_spans:
        length = span.end_mm - span.start_mm
        if length >= required:
            raise ValueError("The doorway insert is expected to be too short for the full train")
        route = routes[span.route]
        name = span.route.split(".")[0].title()
        curve = route.curves[0]
        points = [curve.pose_at(span.start_mm + length * i / 50).point for i in range(51)]
        shapes.append(
            shape("rail", f"Accepted {name} insert rail", [(point.x, point.y) for point in points])
        )
        checks.append(
            check(
                f"{name} span",
                f"{length:.1f} mm of rail versus {required:,.1f} mm required with stopping allowance.",
                "fail",
            )
        )
    checks.append(
        check(
            "Door operation",
            "The existing insert must be removed before opening the door. Moving it as a full-train carrier would retain the doorway conflict.",
            "fail",
        )
    )
    return {
        "id": "east-door-insert",
        "title": "North-east door · reuse the existing insert",
        "family": "connection",
        "wall": "East",
        "status": "fails",
        "summary": "The fitted insert is too short for the full train on either rail and still occupies the door sweep.",
        "checks": checks,
        "shapes": shapes,
    }
