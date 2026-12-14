"""Screen an aisle-side drawer against the circular helix and its support reservations."""

from collections.abc import Sequence
from math import ceil, hypot, sqrt

from maryport_se_helix_access import fascia_crossings, rectangle
from maryport_se_helix_supports import shapes_overlap

type XY = tuple[float, float]
type Bounds = tuple[float, float, float, float]

MIN_TRAVEL = 375
TRAVEL_INCREMENT = 25
REAR_RESERVE = 10
RAIL_SIDE_ALLOWANCE = 50


def crosses_box(points: Sequence[XY], box: Bounds) -> bool:
    west, east, south, north = box
    return (
        min(x for x, _ in points) < east
        and max(x for x, _ in points) > west
        and min(y for _, y in points) < north
        and max(y for _, y in points) > south
    )


def helix_opening(
    course: dict, box: Bounds, stage_height: float, stack: float, stock_half: float
) -> float | None:
    """Conservatively test sampled radial deck strips over the moving stock."""
    cx, cy = course["centre"]
    inner, outer = course["inner_deck_radius"], course["deck_radius"]
    west, east, south, north = box
    openings = []
    for track in course["tracks"]:
        points = track["route"]["core"]
        # Pad the plan and the vertical result for half a plotting interval.
        # A station can carry an entire radial deck strip, not just its own rail.
        interval = max(b[2] - a[2] for a, b in zip(points[:-1], points[1:], strict=True))
        pad = (
            max(stock_half, RAIL_SIDE_ALLOWANCE)
            - RAIL_SIDE_ALLOWANCE
            + interval / 2 * (outer / track["radius"])
        )
        padded = west - pad, east + pad, south - pad, north + pad
        z_pad = interval / 2 * track["grade_percent"] / 100
        for x, y, _, level in points:
            radius = hypot(x - cx, y - cy)
            ux, uy = (x - cx) / radius, (y - cy) / radius
            section = [(cx + radius * ux, cy + radius * uy) for radius in (inner, outer)]
            if crosses_box(section, padded):
                openings.append(level - z_pad - stack - stage_height)
    return min(openings) if openings else None


def gap_to_reserved_envelopes(
    course: dict, open_west: float, open_east: float, south: float, north: float, west_side: bool
) -> float | None:
    """Screen the visible deck and post projections beyond the aisle-facing tray edge."""
    cx, cy = course["centre"]
    radius = course["deck_radius"]
    dy = max(south - cy, cy - north, 0)
    gaps = []
    if dy <= radius:
        dx = sqrt(radius * radius - dy * dy)
        gaps.append(cx - dx - open_east if west_side else open_west - (cx + dx))
    for post in course["access"]["supports"]:
        box = post["footprint"]
        if min(y for _, y in box) >= north or max(y for _, y in box) <= south:
            continue
        post_west = min(x for x, _ in box)
        post_east = max(x for x, _ in box)
        if west_side and post_east >= open_west:
            gaps.append(post_west - open_east)
        elif not west_side and post_west <= open_east:
            gaps.append(open_west - post_east)
    return max(0, min(gaps)) if gaps else None


def drawer_trial(course: dict, trial: dict, fascia: Sequence[XY]) -> dict:
    stages = course["access"]["staging"]
    if not stages or len(stages) != len(course["tracks"]):
        return {
            "clear": False,
            "note": "A full staging road is needed before a tray can be assessed.",
        }

    ys = [sorted((stage["start"][1], stage["end"][1])) for stage in stages]
    south, north = ys[0]
    level = float(stages[0]["railhead_mm"])
    if any(
        abs(stage["railhead_mm"] - level) > 0.1
        or abs(a - south) > 0.1
        or abs(b - north) > 0.1
        or abs(stage["start"][0] - stage["end"][0]) > 0.1
        for stage, (a, b) in zip(stages, ys, strict=True)
    ):
        return {"clear": False, "note": "A shared tray needs matching level stage ends."}

    positions = [stage["start"][0] for stage in stages]
    closed_west = min(positions) - RAIL_SIDE_ALLOWANCE
    closed_east = max(positions) + RAIL_SIDE_ALLOWANCE
    middle = (closed_west + closed_east) / 2
    west_side = middle < 1375
    sections = sorted({south, north, *(y for _, y in fascia if south < y < north)})
    try:
        openings = [fascia_crossings(fascia, y) for y in sections]
    except ValueError:
        return {
            "clear": False,
            "note": "The staging extends beyond the usable fascia cross-sections.",
        }

    widest_west = max(west for west, _ in openings)
    narrowest_east = min(east for _, east in openings)
    fascia_travel = widest_west - closed_west if west_side else closed_east - narrowest_east
    minimum_travel = max(0, fascia_travel + REAR_RESERVE)
    travel = max(MIN_TRAVEL, ceil(minimum_travel / TRAVEL_INCREMENT) * TRAVEL_INCREMENT)
    offset = travel if west_side else -travel
    open_west, open_east = closed_west + offset, closed_east + offset
    sweep_west, sweep_east = min(open_west, closed_west), max(open_east, closed_east)
    swept = sweep_west, sweep_east, south, north
    sweep_polygon = rectangle(sweep_west, sweep_east, south, north)
    door_sweep = [tuple(point) for point in trial["features"]["NE-DOOR-SWING"]]
    door_conflict = shapes_overlap(sweep_polygon, door_sweep)
    remaining = narrowest_east - open_east if west_side else open_west - widest_west
    conflicts = [
        support["id"]
        for support in course["access"]["supports"]
        if crosses_box(support["footprint"], swept)
    ]
    defaults = trial["defaults"]
    stock_half = trial["clearance_model"]["stock_half"]
    opening = helix_opening(course, swept, level, defaults["stack_mm"], stock_half)
    needed = defaults["stock_mm"] + defaults["reserve_mm"]
    on_approach = any(
        sweep_west < x < sweep_east
        and south + 0.1 < y < north - 0.1
        and abs(x - track["route"]["lower_stage_start"][0]) > 0.1
        and abs(height - level) < needed + defaults["stack_mm"]
        for track in course["tracks"]
        for x, y, _, height in track["route"]["lower"]
    )
    obstacles = []
    if remaining <= 0:
        obstacles.append("The open tray reaches the opposite fascia.")
    if conflicts:
        obstacles.append("The sweep intersects trial post positions " + ", ".join(conflicts) + ".")
    if door_conflict:
        obstacles.append("The tray sweep enters the accepted north-east door swing in plan.")
    if opening is not None and opening < needed:
        obstacles.append(f"The circular deck gives {opening:.1f} mm above the moving railhead.")
    if on_approach:
        obstacles.append("A fixed lower approach projects into the tray sweep.")
    return {
        "travel_mm": travel,
        "minimum_travel_mm": minimum_travel,
        "behind_fascia_mm": travel - fascia_travel,
        "opposite_fascia_gap_mm": remaining,
        "reserved_projection_gap_mm": gap_to_reserved_envelopes(
            course, open_west, open_east, south, north, west_side
        ),
        "post_conflicts": conflicts,
        "door_sweep_overlap": door_conflict,
        "deck_opening_mm": opening,
        "clear": not obstacles,
        "note": " ".join(obstacles)
        or "The plan and vertical trial clears. Survey support feet and actual access before use.",
        "closed_polygon": rectangle(closed_west, closed_east, south, north),
        "open_polygon": rectangle(open_west, open_east, south, north),
        "sweep_polygon": sweep_polygon,
    }
