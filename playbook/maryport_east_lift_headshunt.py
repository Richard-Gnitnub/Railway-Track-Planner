"""Test a level R13 headshunt feed to a relocated east-wall lift."""

from itertools import pairwise
from math import atan2, cos, degrees, dist, pi, sin, sqrt

from maryport_se_helix import (
    DECK_HALF,
    RADIUS,
    STAGE_ALLOWANCE,
    STATE,
    STEP,
    STOCK_HALF,
    TRAIN,
    XY,
    Reference,
    compact,
    sample,
    segment_distance_sq,
)
from maryport_se_helix_access import REACH_TRIAL
from maryport_se_helix_supports import edges, inside, separation
from maryport_train_elevator import (
    DECK_WIDTH,
    DEFAULTS,
    END_RESERVE,
    GUIDE_WIDTH,
    LEVELS,
    door_gap,
    footprint,
)
from maryport_wall_elevators import JOINT_GAP_MM, opening_reach, shelf_gap

from railway_track_planner.geometry import Arc, Line, Point, Pose
from railway_track_planner.maryport_operations import load_operations

TRAY_X = 2420.0
BERTH_MM = 1240.0


def extension(reference: Reference) -> tuple[list[XY], float, float, float]:
    """Meet the frozen buffer-end chord and finish on the northbound lift tangent."""
    a, b = reference.tracks["HEADSHUNT"][-2:]
    bearing = atan2(b[1] - a[1], b[0] - a[0])
    straight_mm = (TRAY_X - b[0] - RADIUS * (1 - sin(bearing))) / cos(bearing)
    tangent = Line(Pose(Point(*b), bearing), straight_mm)
    curve = Arc(tangent.end, RADIUS * (pi / 2 - bearing), 1 / RADIUS)
    points = [(row.x, row.y) for row in sample([tangent, curve], "upper feed", lambda _: 0)]
    return points, tangent.length + curve.length, straight_mm, degrees(bearing)


def trim_road(points: list[XY], length: float) -> list[XY]:
    """Keep the first length of a sampled fixed road and interpolate its stop."""
    result = points[:1]
    for a, b in pairwise(points):
        span = dist(a, b)
        if span >= length:
            result.append(tuple(a[i] + (b[i] - a[i]) * length / span for i in range(2)))
            return result
        result.append(b)
        length -= span
    raise ValueError("The south-wall low berth must have the full trial standing length")


def resample(points: list[XY]) -> list[XY]:
    """Measure a sampled road at regular chainage without moving its vertices."""
    sampled = points[:1]
    before = 0.0
    mark = STEP
    for (ax, ay), (bx, by) in pairwise(points):
        length = dist((ax, ay), (bx, by))
        after = before + length
        while mark < after:
            fraction = (mark - before) / length
            sampled.append((ax + (bx - ax) * fraction, ay + (by - ay) * fraction))
            mark += STEP
        before = after
    return [*sampled, points[-1]]


def point_clearance(point: XY, outline: list[tuple[XY, XY]]) -> float:
    return sqrt(min(segment_distance_sq(point, a, b) for a, b in outline))


def sampled_clearance(points: list[XY], target: list[XY], *, polygon: bool = False) -> float:
    """Bound route separation using the largest spacing in the generated centreline."""
    outline = list(edges(target)) if polygon else list(pairwise(target))
    return min(point_clearance(point, outline) for point in points) - STEP / 2


def goods_reversal(reference: Reference) -> float:
    """Stand beyond the last conservative 54 mm plan contact with XO3."""
    operations = load_operations(STATE)
    for state in ("fitted", "removed"):
        start = "NE-UP.east.fixed"
        siding = "GOODS-SIDING.end"
        headshunt = "HEADSHUNT.end"
        if (
            operations.find_path(state, start, siding) is None
            or operations.find_path(state, siding, headshunt) is None
            or operations.find_path(state, start, headshunt) is not None
        ):
            raise ValueError("Expected two R13 traversals with a reversal in the goods siding")
    goods = reference.tracks["GOODS-SIDING"]
    crossover = reference.tracks["XO3"]
    toe_index = min(range(len(goods)), key=lambda i: dist(goods[i], crossover[-1]))
    beyond_toe = goods[toe_index:]
    # The source is piecewise linear. Account for the longest remaining chord
    # when screening a 27 mm trial half-envelope on each road.
    allowance = max(dist(a, b) for a, b in pairwise(beyond_toe)) / 2
    outline = list(pairwise(compact(crossover, 0.2)))
    last_contact = max(
        i
        for i, point in enumerate(beyond_toe)
        if point_clearance(point, outline) <= 2 * STOCK_HALF + allowance + 0.2
    )
    return sum(dist(a, b) for a, b in pairwise(beyond_toe[last_contact + 1 :])) - END_RESERVE


def route_shape(kind: str, label: str, points: list[XY], *, closed: bool = False) -> dict:
    return {"kind": kind, "label": label, "points": points, "closed": closed}


def headshunt_connection(reference: Reference) -> dict:
    """Return the additive feed, lift aperture and south-wall lower berth trial."""
    route, run, tangent, bearing = extension(reference)
    low_level = LEVELS["lower_mm"]
    dock_y = route[-1][1]
    tray_south = dock_y + JOINT_GAP_MM
    tray_north = tray_south + BERTH_MM
    tray = footprint(TRAY_X, DECK_WIDTH, tray_south, tray_north)
    frame = footprint(TRAY_X, GUIDE_WIDTH, tray_south, tray_north)
    lower_path = list(reversed(route)) + reference.tracks["HEADSHUNT"][-2::-1]
    lower_path.extend(reference.tracks["YARD-TANGENT"][-2::-1])
    lower = trim_road(lower_path, BERTH_MM)
    lower_samples = resample(lower)

    board = reference.features["FIXED-BOARD"]
    fascia = reference.features["FASCIA"]
    door = reference.features["NE-DOOR-SWING"]
    deck_margin = min(
        sampled_clearance(points, board, polygon=True) - DECK_HALF
        for points in (route, lower_samples)
    )
    board_gap = min(deck_margin, shelf_gap(frame, board))
    adjacent_gap = sampled_clearance(route, reference.tracks["UP"])
    down_gap = sampled_clearance(route, reference.tracks["DOWN"])
    stock_margin = min(adjacent_gap, down_gap) - 2 * STOCK_HALF
    frame_gap = separation(frame.polygon, reference.tracks["UP"]) - STOCK_HALF
    route_door = min(
        sampled_clearance(points, door) - DECK_HALF for points in (route, lower_samples)
    )
    door_margin = min(route_door, door_gap(frame.polygon, door))
    rail_reach = opening_reach(TRAY_X, tray_south, tray_north, fascia) + STOCK_HALF
    fascia_outline = list(edges(fascia))
    lower_reach = max(point_clearance(point, fascia_outline) for point in lower_samples)
    recovery = max(rail_reach, lower_reach + STEP / 2 + STOCK_HALF)
    goods_standing = goods_reversal(reference)
    usable = BERTH_MM - 2 * END_RESERVE
    spare = usable - TRAIN - STAGE_ALLOWANCE
    lower_opening = -low_level - DEFAULTS["board_mm"]
    well_clear = board_gap > 0 and all(inside(p, board) for p in (route[0], lower[-1]))

    if (
        abs(route[-1][0] - TRAY_X) > 1e-7
        or not well_clear
        or min(stock_margin, frame_gap, door_margin, spare) <= 0
        or recovery > REACH_TRIAL
        or goods_standing <= TRAIN + STAGE_ALLOWANCE
    ):
        raise ValueError("The additive east-lift approach lost an expected nominal fit")

    return {
        "id": "east-headshunt-connection",
        "title": "East wall · headshunt feed",
        "family": "connection",
        "wall": "East",
        "status": "conditional",
        "summary": (
            "Extend the existing headshunt end at R13 level to a relocated south-loading lift. "
            "Reverse in the goods siding to use the headshunt. The lift lowers 415 mm to a fixed "
            "berth beneath the south shelf. An aperture in the existing east shelf is required."
        ),
        "checks": [
            {
                "label": "Existing rail interface",
                "value": f"Frozen headshunt end · {tangent:.1f} mm tangent at "
                f"{bearing:.2f}° north of east, then R{RADIUS:.0f} · {run:.1f} mm at 0%",
                "result": "pass",
            },
            {
                "label": "Viewing well and door",
                "value": f"0 mm well intrusion · {board_gap:.1f} mm to fixed board edge · "
                f"{door_margin:.1f} mm to door sweep in plan",
                "result": "pass",
            },
            {
                "label": "Adjacent Up and Down",
                "value": f"{stock_margin:.1f} mm above two 27 mm trial half-envelopes on the "
                f"new approach · {frame_gap:.1f} mm from frame to trial Up stock envelope",
                "result": "pass",
            },
            {
                "label": "Goods siding reversal",
                "value": f"{goods_standing:,.0f} mm screened standing · reverse via "
                "XO3-YARD through the existing headshunt. The original loco pocket stays fixed.",
                "result": "pass",
            },
            {
                "label": "Train fit and recovery",
                "value": f"{usable:,.0f} mm usable tray and lower berth · {spare:.1f} mm spare after "
                f"reference train and stop allowance · {recovery:.1f} mm far-side reach",
                "result": "pass",
            },
            {
                "label": "Dock and lower berth",
                "value": f"South dock x {TRAY_X:,.0f}, y {dock_y:,.1f} mm · {-low_level} mm travel · "
                f"{lower_opening:.0f} mm nominal lower opening below existing shelf",
                "result": "pass",
            },
            {
                "label": "Shelf and dock structure",
                "value": "New moving shelf aperture clear of the accepted track centrelines. "
                "Check existing legs, frame stiffness, full stock movement and dock locks.",
                "result": "review",
            },
        ],
        "shapes": [
            route_shape("guide", "Lift frame reservation", frame.polygon, closed=True),
            route_shape("deck", "Moving tray and shelf aperture", tray.polygon, closed=True),
            route_shape("approach", "Level headshunt extension", compact(route)),
            route_shape("staging", "Fixed low berth beneath the approach", compact(lower)),
            route_shape(
                "rail", "Moving tray centreline", [(TRAY_X, tray_south), (TRAY_X, tray_north)]
            ),
        ],
        "levels": [
            {"label": "Headshunt feed", "railhead_mm": 0},
            {"label": "Lower fixed berth", "railhead_mm": low_level},
        ],
        "levelNote": "Load northbound at the upper dock. Protect both approaches before lowering. "
        "Reverse south onto the fixed lower berth once the lift is aligned and locked.",
        "evidence": {
            "approach_mm": round(run, 3),
            "dock_y_mm": round(dock_y, 3),
            "stock_margin_mm": round(stock_margin, 3),
            "frame_margin_mm": round(frame_gap, 3),
            "goods_standing_mm": round(goods_standing, 3),
            "reach_mm": round(recovery, 3),
            "door_gap_mm": round(door_margin, 3),
            "lower_buffer_xy_mm": [round(coordinate, 3) for coordinate in lower[-1]],
        },
    }
