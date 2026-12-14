"""Measure route access from the Maryport R13 room and fascia envelopes."""

from collections.abc import Sequence
from itertools import pairwise
from math import ceil, cos, hypot, isclose, pi, sin

type XY = tuple[float, float]

TRAY_WIDTH = 100.0
TRAY_TRAVEL = 375.0
TRAY_REAR_RESERVE = 10.0
SHORT_TRAVEL = 250.0
REACH_TRIAL = 350.0
OPENING_TRIAL = 150.0
R13_FLOOR_TRIAL = 1500.0
RETURN_SAMPLE_STEP = 3.0


def rectangle(west: float, east: float, south: float, north: float) -> list[XY]:
    return [(west, south), (east, south), (east, north), (west, north)]


def fascia_crossings(points: Sequence[XY], y: float) -> tuple[float, float]:
    hits = [
        a[0] + (b[0] - a[0]) * ((y - a[1]) / (b[1] - a[1]))
        for a, b in pairwise(points)
        if min(a[1], b[1]) <= y <= max(a[1], b[1]) and a[1] != b[1]
    ]
    if len(hits) < 2:
        raise ValueError("Expected both sides of the R13 fascia at the lower staging")
    return min(hits), max(hits)


def aisle_contains(point: XY, points: Sequence[XY]) -> bool:
    x, y = point
    crossings = [
        a[0] + (b[0] - a[0]) * ((y - a[1]) / (b[1] - a[1]))
        for a, b in pairwise(points)
        if min(a[1], b[1]) <= y < max(a[1], b[1])
    ]
    return sum(crossing > x for crossing in crossings) % 2 == 1


def nearest_on_edge(point: XY, a: XY, b: XY) -> XY:
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    if not dx and not dy:
        return a
    fraction = ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy)
    position = min(1.0, max(0.0, fraction))
    return a[0] + position * dx, a[1] + position * dy


def distance(a: XY, b: XY) -> float:
    return hypot(a[0] - b[0], a[1] - b[1])


def return_recovery(route: dict, start: XY, fascia: Sequence[XY]) -> dict:
    # The lower lead follows a short tangent and a westward R600 semicircle.
    radius = (route["mouth_xy"][0] - start[0]) / 2
    centre_x = start[0] + radius
    intervals = ceil(pi * radius / RETURN_SAMPLE_STEP)
    sample_step = pi * radius / intervals
    candidates = []
    for i in range(intervals + 1):
        angle = pi * i / intervals
        point = centre_x + radius * cos(angle), start[1] - radius * sin(angle)
        if aisle_contains(point, fascia):
            continue
        opening = min(
            (nearest_on_edge(point, a, b) for a, b in pairwise(fascia)),
            key=lambda candidate: distance(point, candidate),
        )
        candidates.append((distance(point, opening), point, opening))
    if not candidates:
        raise ValueError("Expected a covered part of the lower return")
    reach, point, opening = max(candidates)
    return {
        "reach_mm": reach,
        "sampled_allowance_mm": sample_step / 2,
        "point": point,
        "fascia": opening,
        "sample_step_mm": sample_step,
    }


def access_study(trial: dict, *, fascia: Sequence[XY] | None = None) -> dict:
    """Return trial access dimensions and drawable outlines; coordinates use the R13 datum."""
    if fascia is None:
        fascia = [tuple(point) for point in trial["features"]["FASCIA"]]
    route = trial["cassette_options"]["longer"]["route"]
    # Bounds derived from tangents may have floating-point dust at whole millimetres.
    x, south = tuple(round(value, 6) for value in route["lower_stage_start"])
    x_end, north = tuple(round(value, 6) for value in route["lower_stage_end"])
    if not isclose(x_end, x, abs_tol=1e-6) or north <= south:
        raise ValueError("The access trial requires the straight west staging road")
    stage_railhead = route["lower"][-1][3]
    raw_stage = north - south
    usable = trial["lower_stage_usable"]
    train = trial["trial_consist"]
    stopping = trial["stage_allowance"]
    spare = usable - train - stopping
    if spare < 0 or raw_stage < usable:
        raise ValueError("The train and stopping allowance do not fit on the tray")

    # A straight north-south rail has a linear cross-section to each straight
    # fascia segment. Check the stage limits and each vertex within the stage.
    sections = sorted({south, north, *(y for _, y in fascia if south < y < north)})
    openings = [(y, *fascia_crossings(fascia, y)) for y in sections]
    fascia_edge = [(west, y) for y, west, _ in openings]
    max_west, limiting_y = max((west, y) for y, west, _ in openings)
    min_west = min(west for _, west, _ in openings)
    if x >= min_west:
        raise ValueError("Expected the fixed lower stage to sit behind the west fascia")

    # The parked tray sits behind the fascia. To open it completely, its
    # entire rear edge must clear the most aisle-side fascia projection.
    half_width = TRAY_WIDTH / 2
    closed_west, closed_east = x - half_width, x + half_width
    open_west, open_east = closed_west + TRAY_TRAVEL, closed_east + TRAY_TRAVEL
    minimum_travel = max_west - closed_west
    rear_clearance = open_west - max_west
    shortfall = max_west - closed_west - SHORT_TRAVEL
    # The outer west tangent of the oval is its closest boundary. It lies
    # inside this north-south access band, so its x value bounds the gap.
    oval_width, oval_length = trial["cassette_options"]["longer"]["footprint_mm"]
    room_east = max(point[0] for point in trial["features"]["ROOM"])
    oval_west = room_east - 50 - oval_width
    southern_centre = 50 + oval_width / 2
    northern_centre = southern_centre + oval_length - oval_width
    if max(south, southern_centre) >= min(north, northern_centre):
        raise ValueError("Expected the oval's straight deck edge alongside the access band")
    far_edge = min(oval_west, *(east for _, _, east in openings))
    corridor = far_edge - open_east
    if rear_clearance < TRAY_REAR_RESERVE or shortfall <= 0 or corridor <= 0:
        raise ValueError("The reviewed draw-out trial and short-stroke counterexample changed")

    # Other track at this level is the lower return. Its approach arc stays
    # south of the tray. It touches the moving track only at the docking joint.
    if any(
        closed_west <= point[0] <= open_east
        and south < point[1] <= north
        and not isclose(point[0], x, abs_tol=0.01)
        for point in route["lower"]
    ):
        raise ValueError("A separate lower approach track projects into the tray sweep")

    start, end = (x, south), (x, north)
    stock_half = trial["clearance_model"]["stock_half"]
    recovery = return_recovery(route, start, fascia)
    recovery["far_side_reach_mm"] = (
        recovery["reach_mm"] + recovery["sampled_allowance_mm"] + stock_half
    )
    return {
        "staging": {
            "start": start,
            "end": end,
            "railhead_mm": stage_railhead,
            "raw_mm": raw_stage,
            "usable_mm": usable,
            "train_mm": train,
            "stopping_mm": stopping,
            "spare_mm": spare,
        },
        "fixed": {
            "reach_min_mm": min_west - x,
            "reach_max_mm": max_west - x,
            "far_side_reach_mm": max_west - x + stock_half,
            "limiting_y": limiting_y,
            "limiting_fascia_x": max_west,
            "reach_limit_mm": REACH_TRIAL,
            "polygon": [start, *fascia_edge, end],
        },
        "drawer": {
            "width_mm": TRAY_WIDTH,
            "travel_mm": TRAY_TRAVEL,
            "minimum_travel_mm": minimum_travel,
            "rear_reserve_mm": TRAY_REAR_RESERVE,
            "travel_with_reserve_mm": minimum_travel + TRAY_REAR_RESERVE,
            "fascia_clearance_mm": rear_clearance,
            "corridor_mm": corridor,
            "far_edge_x": far_edge,
            "closed_polygon": rectangle(closed_west, closed_east, south, north),
            "open_polygon": rectangle(open_west, open_east, south, north),
            "sweep_polygon": rectangle(closed_west, open_east, south, north),
            "short_travel_mm": SHORT_TRAVEL,
            "shortfall_mm": shortfall,
        },
        "workspace": {
            "opening_target_mm": OPENING_TRIAL,
            "r13_railhead_floor_trial_mm": R13_FLOOR_TRIAL,
        },
        "return_recovery": recovery,
    }
