"""Check support and lower staging reservations for the Maryport circular helix trials."""

from collections import defaultdict
from itertools import pairwise
from math import ceil, cos, floor, hypot, pi, radians, sin, sqrt

from maryport_circular_routes import ring, track_route
from maryport_se_helix import (
    DEFAULTS,
    EASING,
    RAW_STAGE,
    Reference,
    Sample,
    easing,
    extend,
    pt,
    rolling_down,
    sample,
)
from maryport_se_helix_access import (
    REACH_TRIAL,
    aisle_contains,
    distance,
    fascia_crossings,
    nearest_on_edge,
)
from maryport_se_helix_supports import (
    DRAW_CHORD_ALLOWANCE,
    STOCK_HALF,
    separation,
    shoe,
    support_entry,
)

from railway_track_planner.geometry import Arc, Curve, Line

DUAL_CENTRE = 1840, 900
DUAL_STAGE_Y = 1600
DUAL_STAGE_DROP = 54.5
DUAL_UPPER_HOLD = 300


def dual_tracks_clearance(first: list[Sample], second: list[Sample]) -> dict:
    # Track-centre test for parallel runs and conservative band test for
    # separated tiers. The two tracks are sampled at most 3 mm apart.
    band = 40 + STOCK_HALF
    grid = defaultdict(list)
    for row in first:
        grid[floor(row.x / band), floor(row.y / band)].append(row)
    lateral, pitch = float("inf"), float("inf")
    tight_spot = None
    for a in second:
        cx, cy = floor(a.x / band), floor(a.y / band)
        for i in range(cx - 1, cx + 2):
            for j in range(cy - 1, cy + 2):
                for b in grid[i, j]:
                    plan = hypot(a.x - b.x, a.y - b.y)
                    if plan > band:
                        continue
                    height = abs(a.z - b.z)
                    if height < 10:
                        lateral = min(lateral, plan)
                    elif height < pitch:
                        pitch = height
                        tight_spot = [a.location, b.location]
    if tight_spot is None or lateral == float("inf"):
        raise ValueError("Expected both paired roads and separated passes in the dual helix")
    return {
        "min_plan_centres_mm": round(lateral, 2),
        "min_nominal_body_gap_mm": round(lateral - 2 * STOCK_HALF, 2),
        "min_cross_level_pitch_mm": round(pitch, 2),
        "limiting_points": tight_spot,
    }


def dual_course(reference: Reference) -> dict:
    tracks = []
    raw_pairs = []
    cx, cy = DUAL_CENTRE
    mouth_z = -DEFAULTS["mouth_below_r13_mm"]
    for label, radius in (("Inner R750", 750), ("Outer R810", 810)):
        grade = 90 / (2 * pi * radius)
        mouth = pt(cx - radius, cy, -pi / 2)
        upper_length = RAW_STAGE + EASING + DUAL_UPPER_HOLD
        upper: list[Curve] = [Line(pt(mouth.x, cy + upper_length, -pi / 2), upper_length)]
        core = ring(mouth, radius, 3)
        lower: list[Curve] = [Arc(core[-1].end, pi * radius, 1 / radius)]
        extend(lower, DUAL_STAGE_Y - cy)
        lower_hold = DUAL_STAGE_DROP / grade - EASING / 2
        extend(lower, RAW_STAGE)
        route = track_route(
            reference,
            upper,
            core,
            lower,
            grade=grade,
            upper_hold=DUAL_UPPER_HOLD,
            lower_hold=lower_hold,
        )
        core_run = sum(part.length for part in core)
        raw_pairs.append(
            sample(
                upper,
                "upper",
                lambda s: mouth_z + grade * (DUAL_UPPER_HOLD + EASING / 2 - easing(s - RAW_STAGE)),
                -upper_length,
            )
            + sample(core, "core", lambda s: mouth_z - grade * s)
            + sample(
                lower,
                "lower",
                lambda s: mouth_z - 270 - grade * rolling_down(s, lower_hold),
                core_run,
            )
        )
        tracks.append(
            {
                "label": label,
                "radius": radius,
                "grade_percent": 100 * grade,
                "pitch_mm": 90,
                "turns": 3,
                "route": route,
            }
        )

    paired = dual_tracks_clearance(*raw_pairs)
    if (
        abs(tracks[0]["route"]["lower"][-1][3] - tracks[1]["route"]["lower"][-1][3]) > 0.001
        or paired["min_plan_centres_mm"] < 59.5
        or paired["min_cross_level_pitch_mm"] < 85
    ):
        raise ValueError("The paired circular roads lost staging height or planned spacing")
    return {
        "label": "R750/R810 double track",
        "centre": list(DUAL_CENTRE),
        "deck_radius": 850,
        "inner_deck_radius": 710,
        "tracks": tracks,
        "paired": paired,
        "note": "Two independent cassette roads with paired east-side staging. Access depth is a plan trial.",
    }


def route_bands(course: dict) -> dict:
    centre_x, centre_y = course["centre"]
    bands = {}
    for track in course["tracks"]:
        prefix = track["label"]
        radius = track["radius"]
        bands[f"{prefix} core"] = [
            (centre_x + radius * cos(radians(deg)), centre_y + radius * sin(radians(deg)))
            for deg in range(0, 361, 2)
        ]
        for key in ("upper", "lower"):
            bands[f"{prefix} {key}"] = [(x, y) for x, y, *_ in track["route"][key]]
    return bands


def bearing_reservations(trial: dict, course: dict) -> dict:
    centre_x, centre_y = origin = tuple(course["centre"])
    bearings = []
    rejections = []
    inner = min(track["radius"] for track in course["tracks"])
    inside = course["inner_deck_radius"]
    post_radius = inside - 45
    # The two-track ring uses a 40 mm inner margin. Stop its shoes 5 mm farther in
    # than on the wider single-track ring so their tips miss the inner stock band.
    toe_radius = min(inside + 12, inner - STOCK_HALF - 5)
    shelf = [[tuple(p) for p in trial["features"][key]] for key in ("FIXED-BOARD", "NE-LIFT-OUT")]
    bands = route_bands(course)
    top = max(track["route"]["mouth"] for track in course["tracks"]) - trial["defaults"]["stack_mm"]

    for angle in range(0, 360, 30):
        # Keep a west-side opening at the core mouth and an east-side opening
        # where the larger circle's second mouth can be placed.
        if angle in (0, 180):
            continue
        unit = cos(radians(angle)), sin(radians(angle))
        position = centre_x + unit[0] * post_radius, centre_y + unit[1] * post_radius
        bearing = shoe(origin, unit, post_radius, toe_radius)
        record = support_entry(
            f"H{angle:03d}", position, bearing, bands, shelf, top, trial["defaults"]["board_mm"]
        )
        record["station_mm"] = round(inner * radians(angle), 2)
        if min(record["support_clearance_mm"], record["shoe_clearance_mm"]) > 0:
            bearings.append(record)
        else:
            rejections.append(record)

    if len(bearings) < 4:
        raise ValueError(
            "Fewer than four circular bearing reservations leave the proposed routes clear"
        )
    stations = [item["station_mm"] for item in bearings]
    maximum_gap = max(b - a for a, b in pairwise([*stations, stations[0] + inner * radians(360)]))
    example = bearings[0]
    angle = int(example["id"][1:])
    unit = cos(radians(angle)), sin(radians(angle))
    overlong = shoe(origin, unit, post_radius, inner - 15)
    bad = min(separation(overlong, band) for band in bands.values()) - STOCK_HALF
    if bad >= 0:
        raise ValueError("The circular bearing failure example no longer fouls the stock band")
    return {
        "supports": bearings,
        "rejected_supports": rejections,
        "min_support_clearance_mm": min(item["support_clearance_mm"] for item in bearings),
        "min_bearing_clearance_mm": min(item["shoe_clearance_mm"] for item in bearings),
        "max_bearing_gap_mm": round(maximum_gap, 1),
        "failed_case": {
            "id": f"{example['id']} overlong bearing",
            "shoe": overlong,
            "center": example["center"],
            "clearance_mm": round(bad - DRAW_CHORD_ALLOWANCE, 2),
        },
    }


def staging_reach(
    trial: dict, course: dict, track: dict, fascia: list[tuple[float, float]]
) -> dict:
    route = track["route"]
    x, south = tuple(round(v, 6) for v in route["lower_stage_start"])
    x_end, north = tuple(round(v, 6) for v in route["lower_stage_end"])
    if x != x_end or north <= south:
        raise ValueError("Circular access expects a straight north-facing lower staging road")
    raw = north - south
    reach = []
    aisle = []
    direct_frontage = True
    centre_x, centre_y = course["centre"]
    deck_radius = course["deck_radius"]
    half_tray = 50
    sections = {south, north, *(y for _, y in fascia if south < y < north)}
    sections.update(
        y for y in (centre_y - deck_radius, centre_y, centre_y + deck_radius) if south < y < north
    )
    intervals = ceil((north - south) / 3)
    sections.update(south + (north - south) * i / intervals for i in range(1, intervals))
    for y in sorted(sections):
        point = x, y
        try:
            west, east = fascia_crossings(fascia, y)
        except ValueError:
            direct_frontage = False
            if aisle_contains(point, fascia):
                front = point
            else:
                front = min(
                    (nearest_on_edge(point, a, b) for a, b in pairwise(fascia)),
                    key=lambda match: distance(point, match),
                )
            reach.append((distance(point, front), point, front))
            continue
        front = (min(east, max(west, x)), y)
        reach.append((distance(point, front), point, front))
        if abs(y - centre_y) <= deck_radius:
            extent = sqrt(max(0, deck_radius**2 - (y - centre_y) ** 2))
            if x < centre_x:
                clearance = min(east, centre_x - extent) - max(west, x + half_tray)
            else:
                clearance = min(east, x - half_tray) - max(west, centre_x + extent)
            aisle.append(max(0, clearance))
    maximum, reach_point, fascia_point = max(reach)
    far_side = maximum + trial["clearance_model"]["stock_half"]
    usable = trial["lower_stage_usable"]
    spare = min(usable, raw) - trial["trial_consist"] - trial["stage_allowance"]
    if usable > raw or spare < 0:
        raise ValueError("Circular lower staging loses the trial train's usable length")
    return {
        "label": track["label"],
        "start": [x, south],
        "end": [x, north],
        "reach_mm": round(maximum, 2),
        "far_side_reach_mm": round(far_side, 2),
        "railhead_mm": route["lower"][-1][3],
        "usable_mm": usable,
        "spare_mm": round(spare, 2),
        "aisle_gap_mm": round(min(aisle), 2) if aisle else None,
        "reach_fits": direct_frontage and far_side <= REACH_TRIAL,
        "direct_frontage": direct_frontage,
        "fascia_point": fascia_point,
        "reach_point": reach_point,
    }


def circle_access(trial: dict, course: dict, fascia: list[tuple[float, float]]) -> dict:
    """Return a fixed-access and inboard support screen for one circular layout."""
    return {
        **bearing_reservations(trial, course),
        "reach_limit_mm": REACH_TRIAL,
        "staging": [staging_reach(trial, course, track, fascia) for track in course["tracks"]],
    }
