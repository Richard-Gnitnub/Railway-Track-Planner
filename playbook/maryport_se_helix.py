"""Generate the south-east Maryport oval study from the accepted R13 geometry."""

import argparse
import json
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from itertools import pairwise
from math import acos, atan2, ceil, cos, floor, pi, sin
from pathlib import Path
from typing import NamedTuple

from maryport_se_helix_access import access_study
from maryport_se_helix_supports import support_study

from railway_track_planner.geometry import Arc, Curve, Line, Point, Polyline, Pose, angle_delta
from railway_track_planner.storage import digest, layout_hash, recover

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STATE = ROOT / "layouts/maryport/state.json"
R13_SOURCE = STATE.parent / "revisions/R13.json"
R13_SHA256 = "8e3cad0d317b4cbb1bae9f123be0cea06c26ff3f27d83420d024dca546027f6f"
TEMPLATE = HERE / "maryport_se_helix_viewer.html"
ASSETS = HERE / "assets"

RADIUS = 600.0
RUN = 4500.0
TANGENT = (RUN - 2 * pi * RADIUS) / 2
GRADE = 0.02
STOCK_HALF = 27
DECK_HALF = 50
MOUTH = Point(1450, 950)
EASING = 300.0
RAW_STAGE = 1280
USABLE_STAGE = RAW_STAGE - 30
TRAIN = 1173.644
HOLD = 600.0
UPPER_HOLD = 300.0
LONG_HOLD = 1800.0
LIVE_LEVEL = 180.0
STEP = 3.0
STAGE_ALLOWANCE = 20
BOARD = ("FIXED-BOARD", "NE-LIFT-OUT")
FEATURES_TO_DRAW = ("ROOM", "FASCIA", *BOARD, "NE-DOOR-SWING", "PLATFORM")
DEFAULTS = {
    "board_mm": 40,
    "stack_mm": 12,
    "stock_mm": 70,
    "reserve_mm": 5,
    "mouth_below_r13_mm": 115,
}

type XY = tuple[float, float]
type Track = dict[str, list[XY]]
type Location = tuple[float, float, float, float]


@dataclass(frozen=True)
class Reference:
    features: dict[str, list[XY]]
    tracks: Track
    board_masks: list[list[XY]]


class Sample(NamedTuple):
    x: float
    y: float
    station: float
    z: float
    heading: float
    section: str

    @property
    def location(self) -> Location:
        return (self.x, self.y, self.station, self.z)


def accepted_reference() -> Reference:
    layout = recover(STATE)
    if (
        layout.id != "maryport"
        or layout.revision != "R13"
        or layout_hash(layout) != R13_SHA256
        or digest(R13_SOURCE.read_bytes()) != R13_SHA256
    ):
        raise ValueError("The oval study requires the exact accepted Maryport R13 baseline")

    features = {
        feature.id: [(point.x, point.y) for point in feature.points] for feature in layout.features
    }
    tracks = {}
    for element in layout.elements:
        if len(element.routes) != 1 or len(element.routes[0].curves) != 1:
            raise ValueError(f"Unexpected accepted geometry for {element.id}")
        curve = element.routes[0].curves[0]
        if not isinstance(curve, Polyline):
            raise ValueError(f"Expected accepted polyline for {element.id}")
        tracks[element.id] = [(point.x, point.y) for point in curve.points]
    return Reference(features, tracks, [compact(features[key], 0.35) for key in BOARD])


def pt(x: float, y: float, heading: float) -> Pose:
    return Pose(Point(x, y), heading)


def extend(curves: list[Curve], length: float, radius: float | None = None) -> None:
    new = Arc(curves[-1].end, length, 1 / radius) if radius else Line(curves[-1].end, length)
    curves.append(new)


def loop(lap_run: float = RUN) -> list[Curve]:
    straight = (lap_run - 2 * pi * RADIUS) / 2
    first = Line(Pose(MOUTH, -pi / 2), MOUTH.y - 700)
    lap: list[Curve] = [first]
    extend(lap, pi * RADIUS, RADIUS)
    extend(lap, straight)
    extend(lap, pi * RADIUS, RADIUS)
    extend(lap, straight - first.length)
    return check_lap(lap, lap_run)


def south_mouth_lap() -> list[Curve]:
    lap: list[Curve] = [Arc(pt(2050, 100, 0), pi * RADIUS / 2, 1 / RADIUS)]
    extend(lap, TANGENT)
    extend(lap, pi * RADIUS, RADIUS)
    extend(lap, TANGENT)
    extend(lap, pi * RADIUS / 2, RADIUS)
    return check_lap(lap)


def check_lap(lap: list[Curve], lap_run: float = RUN) -> list[Curve]:
    check_join(lap[-1], lap[0])
    if abs(sum(curve.length for curve in lap) - lap_run) > 1e-8:
        raise ValueError(f"The helix lap must run {lap_run:,.0f} mm")
    return lap


def live_lead(tracks: Track) -> list[Curve]:
    # Reverse curves with one straight body length between them.
    diagonal = 260
    delta = 2570 - MOUTH.x
    a, b = 0, pi / 2
    for _ in range(64):
        half = (a + b) / 2
        if 2 * RADIUS * (1 - cos(half)) + diagonal * sin(half) < delta:
            a = half
        else:
            b = half
    theta = (a + b) / 2
    forward = 2 * RADIUS * sin(theta) + diagonal * cos(theta)
    toe_y = MOUTH.y + forward
    east_up = [y for x, y in tracks["UP"] if abs(x - 2570) < 1e-7]
    if not min(east_up) + 100 < toe_y < max(east_up) - 100:
        raise ValueError("The proposed Up toe falls outside the reserved host tangent")
    curves: list[Curve] = [Arc(pt(2570, toe_y, -pi / 2), RADIUS * theta, -1 / RADIUS)]
    extend(curves, diagonal)
    extend(curves, RADIUS * theta, RADIUS)
    return curves


def wall_lead() -> list[Curve]:
    def translate(start: Pose, lateral: float, radius: float) -> list[Curve]:
        theta = acos(1 - abs(lateral) / (2 * radius))
        sign = 1 if lateral > 0 else -1
        first = Arc(start, radius * theta, sign / radius)
        return [first, Arc(first.end, radius * theta, -sign / radius)]

    route = translate(pt(1550, 3157.5, pi), -92.5, 600)
    extend(route, route[-1].end.x - 810)
    extend(route, 760 * pi / 2, 760)
    extend(route, route[-1].end.y - 825)
    extend(route, 760 * pi / 2, 760)
    slide = 2 * 650 * sin(acos(1 - 35 / (2 * 650)))
    extend(route, 2050 - slide - route[-1].end.x)
    route.extend(translate(route[-1].end, 35, 650))
    return route


def arrange_lower() -> list[Curve]:
    curves: list[Curve] = [Line(Pose(MOUTH, -pi / 2), 50.0)]
    extend(curves, pi * RADIUS, -RADIUS)
    extend(curves, RAW_STAGE)
    return curves


def east_lower() -> list[Curve]:
    route: list[Curve] = [Arc(pt(2050, 100, 0), pi * RADIUS / 2, 1 / RADIUS)]
    extend(route, LONG_HOLD + EASING - route[0].length)
    extend(route, RAW_STAGE)
    return route


def easing(t: float) -> float:
    if t <= 0:
        return 0.0
    if t < EASING:
        return t * t / (2 * EASING)
    return t - EASING / 2


def rolling_down(t: float, hold: float) -> float:
    if t <= hold:
        return t
    if t <= hold + EASING:
        d = t - hold
        return hold + d - d * d / (2 * EASING)
    return hold + EASING / 2


def sample(
    curves: list[Curve], section: str, z: Callable[[float], float], offset: float = 0
) -> list[Sample]:
    points = []
    station = 0
    for curve in curves:
        count = max(1, ceil(curve.length / STEP))
        for i in range(count + 1):
            if i == 0 and points:
                continue
            t = curve.length * (i / count)
            position = curve.pose_at(t)
            points.append(
                Sample(
                    position.x,
                    position.y,
                    station + t + offset,
                    z(station + t),
                    position.heading,
                    section,
                )
            )
        station += curve.length
    return points


def compact(points: list[XY], tolerance: float = 0.65) -> list[XY]:
    if len(points) <= 2:
        return points
    distance, cut = max(
        (segment_distance_sq(p, points[0], points[-1]), i) for i, p in enumerate(points[1:-1], 1)
    )
    if distance <= tolerance * tolerance:
        return [points[0], points[-1]]
    return compact(points[: cut + 1], tolerance)[:-1] + compact(points[cut:], tolerance)


def segment_distance_sq(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    q = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length)) if length else 0
    return (p[0] - a[0] - q * dx) ** 2 + (p[1] - a[1] - q * dy) ** 2


def contains(point: XY, polygon: list[XY]) -> bool:
    x, y = point
    return bool(
        sum(
            (b[1] > y) != (a[1] > y) and x < (a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
            for a, b in pairwise(polygon)
        )
        % 2
    )


def board_cover(row: Sample, masks: list[list[XY]]) -> bool:
    x, y, _, _, heading, _ = row
    nx, ny = -sin(heading), cos(heading)
    return any(
        contains((x + nx * d, y + ny * d), polygon)
        for d in (-STOCK_HALF, 0, STOCK_HALF)
        for polygon in masks
    )


def group_board(rows: list[Sample], masks: list[list[XY]]) -> list[dict]:
    # Preserve full chainage range for interactive sections and report the highest rail.
    regions = []
    current = []
    for row in rows:
        if board_cover(row, masks):
            current.append(row)
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    return [
        {"range": [part[0].station, part[-1].station], "max_z": peak.z, "point": peak.location}
        for part in regions
        for peak in [max(part, key=lambda p: p.z)]
    ]


def check_existing_contacts(rows: list[Sample], tracks: Track) -> dict[str, Location]:
    """Detect sample points whose centre lies near a fixed track (plan only)."""
    cell = 90
    grid = defaultdict(list)
    for key, points in tracks.items():
        for a, b in pairwise(points):
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            for ix in range(floor((x0 - 50) / cell), floor((x1 + 50) / cell) + 1):
                for iy in range(floor((y0 - 50) / cell), floor((y1 + 50) / cell) + 1):
                    grid[ix, iy].append((key, a, b))
    hits = {}
    for row in rows:
        for key, a, b in grid.get((floor(row[0] / cell), floor(row[1] / cell)), ()):
            if key not in hits and segment_distance_sq(row, a, b) <= 50**2:
                hits[key] = row.location
    return hits


def verify_upper(upper_rows: list[Sample], host: str | None, tracks: Track) -> None:
    """Test transverse new-centreline crossings after the authorized toe."""
    cell = 90
    grid = defaultdict(list)
    for name, path in tracks.items():
        for first, last in pairwise(path):
            for ix in range(
                floor(min(first[0], last[0]) / cell), floor(max(first[0], last[0]) / cell) + 1
            ):
                for iy in range(
                    floor(min(first[1], last[1]) / cell), floor(max(first[1], last[1]) / cell) + 1
                ):
                    grid[ix, iy].append((name, first, last))

    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    toe = upper_rows[0]
    if host:
        a, b = min(pairwise(tracks[host]), key=lambda pair: segment_distance_sq(toe, *pair))
        if segment_distance_sq(toe, a, b) > 1e-14:
            raise ValueError(f"Upper toe misses the {host} centreline")
        heading = atan2(b[1] - a[1], b[0] - a[0])
        if min(abs(angle_delta(toe.heading, heading + sign)) for sign in (0, pi)) > 1e-9:
            raise ValueError(f"Upper toe misses the {host} tangent")
    for a, b in pairwise(upper_rows):
        for ix in range(floor(min(a[0], b[0]) / cell), floor(max(a[0], b[0]) / cell) + 1):
            for iy in range(floor(min(a[1], b[1]) / cell), floor(max(a[1], b[1]) / cell) + 1):
                for name, c, d in grid.get((ix, iy), ()):
                    cross_ab = orient(a, b, c) * orient(a, b, d)
                    cross_cd = orient(c, d, a) * orient(c, d, b)
                    if cross_ab < -1e-9 and cross_cd < -1e-9:
                        raise ValueError(f"Upper approach crosses {name} away from its host toe")


def check_self(rows: list[Sample]) -> dict[str, dict]:
    # Treat each band as deck half-width plus the trial moving body half-envelope.
    # Skip the contiguous line around a joint and record the worst separate pass.
    distance = DECK_HALF + STOCK_HALF
    grid = defaultdict(list)
    groups = {}
    for row in rows:
        x, y, s, z, _, piece = row
        cell = (floor(x / distance), floor(y / distance))
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                for other in grid.get((i, j), ()):
                    if (
                        s - other[2] < 380
                        or (x - other[0]) ** 2 + (y - other[1]) ** 2 > distance**2
                    ):
                        continue
                    kind = other[5] + "/" + piece
                    dz = abs(z - other[3])
                    if kind not in groups or groups[kind]["pitch"] > dz:
                        groups[kind] = {"pitch": dz, "a": other.location, "b": row.location}
        grid[cell].append(row)
    return groups


def xyz_draw(rows: list[Sample]) -> list[list[float]]:
    # Retain kink and plateau transitions with small enough samples for plotting.
    return [[round(v, 3) for v in p.location] for p in (*rows[::8], rows[-1])]


def check_join(first: Curve, second: Curve) -> None:
    if first.end.point.distance_to(second.start.point) > 1e-8:
        raise ValueError("Discontinuous centreline at approach or lap boundary")
    if abs(angle_delta(first.end.heading, second.start.heading)) > 1e-9:
        raise ValueError("Discontinuous tangent at approach or lap boundary")


def analyse(
    upper_curves: list[Curve],
    mode: str,
    reference: Reference,
    *,
    lap_run: float = RUN,
    grade: float = GRADE,
) -> dict:
    length = sum(curve.length for curve in upper_curves)
    if mode == "live":

        def high(s: float) -> float:
            return -grade * easing(s - LIVE_LEVEL)
    elif mode == "wall":

        def high(s: float) -> float:
            return -grade * easing(s - 150)
    else:

        def high(s: float) -> float:
            return -DEFAULTS["mouth_below_r13_mm"] + grade * (
                UPPER_HOLD + EASING / 2 - easing(s - RAW_STAGE)
            )

    mouth = high(length)
    core = (south_mouth_lap() if mode == "wall" else loop(lap_run)) * 3
    lower = east_lower() if mode == "wall" else arrange_lower()
    hold = LONG_HOLD if mode == "wall" else HOLD
    curves = upper_curves + core + lower
    for first, second in pairwise(curves):
        check_join(first, second)
    room = reference.features["ROOM"]
    room_width = max(x for x, _ in room)
    room_depth = max(y for _, y in room)
    for curve in curves:
        x0, y0, x1, y1 = curve.bounds()
        if not (40 < x0 <= x1 < room_width - 40 and 40 < y0 <= y1 < room_depth - 40):
            raise ValueError("A proposed centreline leaves the trial room setback")
        if isinstance(curve, Arc) and 1 / abs(curve.signed_curvature) < RADIUS - 1e-9:
            raise ValueError("An approach uses a radius below R600")

    upper_rows = sample(upper_curves, "upper", high, -length)
    verify_upper(
        upper_rows, {"cassette": None, "live": "UP", "wall": "DOWN"}[mode], reference.tracks
    )
    core_run = 3 * lap_run
    core_rows = sample(core, "core", lambda s: mouth - grade * s)
    low_rows = sample(
        lower, "lower", lambda s: mouth - core_run * grade - grade * rolling_down(s, hold), core_run
    )
    core_and_lower = core_rows + low_rows[1:]
    return {
        "length": length,
        "mouth": mouth,
        "mouth_xy": core_rows[0].location[:2],
        "upper_start": upper_rows[0].location,
        "lower_stage_start": [lower[-1].start.x, lower[-1].start.y],
        "lower_stage_end": [lower[-1].end.x, lower[-1].end.y],
        "upper": xyz_draw(upper_rows),
        "core": xyz_draw(core_rows),
        "lower": xyz_draw(low_rows),
        "board": group_board(core_and_lower, reference.board_masks),
        "upper_board": group_board(upper_rows, reference.board_masks),
        "fixed_tracks": check_existing_contacts(core_and_lower, reference.tracks),
        "local": check_self(upper_rows + core_and_lower[1:]),
    }


def validate_trial(options: dict) -> None:
    if USABLE_STAGE < TRAIN + STAGE_ALLOWANCE:
        raise ValueError("The trial train and stopping room do not fit the lower staging")
    detached, short, wall = (options[name] for name in ("cassette", "live", "wall"))
    if detached["upper_board"] or not short["upper_board"] or not wall["upper_board"]:
        raise ValueError("The upper approaches no longer have the reviewed shelf overlaps")
    for name, option in options.items():
        if (
            not option["board"]
            or not {"UP", "DOWN", "YARD-TANGENT"} <= option["fixed_tracks"].keys()
        ):
            raise ValueError(f"Expected R13 clearance checks are missing from {name}")
        if not {"core/core", "core/lower", "upper/core"} <= option["local"].keys():
            raise ValueError(f"Expected interdeck clearance checks are missing from {name}")

    stock_and_allowance = DEFAULTS["stock_mm"] + DEFAULTS["reserve_mm"]

    def shelf_clearance(option: dict) -> float:
        return -max(band["max_z"] for band in option["board"]) - DEFAULTS["board_mm"]

    detached_pitch = min(pass_["pitch"] for pass_ in detached["local"].values())
    detached_deck = detached_pitch - DEFAULTS["stack_mm"]
    wall_rail = -max(wall["fixed_tracks"][name][3] for name in ("UP", "DOWN", "YARD-TANGENT"))
    if not (
        min(detached_deck, shelf_clearance(detached)) > stock_and_allowance
        and detached_deck < stock_and_allowance + 2
        and shelf_clearance(short) < 0
        and shelf_clearance(wall) < stock_and_allowance
        and wall_rail - DEFAULTS["board_mm"] > stock_and_allowance
    ):
        raise ValueError("The trial no longer yields the reviewed clearance outcomes")


def cassette_preset(
    label: str,
    description: str,
    stack_mm: float,
    *,
    lap_run: float = RUN,
    grade: float = GRADE,
    route: dict | None = None,
) -> dict:
    straight = (lap_run - 2 * pi * RADIUS) / 2
    preset = {
        "label": label,
        "description": description,
        "stack_mm": stack_mm,
        "rise_mm": 3 * lap_run * grade,
        "pitch_mm": lap_run * grade,
        "grade_percent": 100 * grade,
        "footprint_mm": [1300, 1300 + straight],
        "core_run_mm": 3 * lap_run,
    }
    if route is not None:
        preset["route"] = route
    return preset


def cassette_variants(upper: list[Curve], reference: Reference, original: dict) -> dict[str, dict]:
    # Increase the lap pitch with either more grade in the original footprint
    # or more developed length at the original 2% grade.
    higher_pitch = 95
    steeper_grade = higher_pitch / RUN
    longer_run = higher_pitch / GRADE
    standard_stack = DEFAULTS["stack_mm"]
    presets = {
        "original": cassette_preset(
            "Original clearance trial",
            "90 mm pitch, 2% core and the original 12 mm effective deck stack.",
            standard_stack,
        ),
        "thin": cassette_preset(
            "8 mm effective deck stack",
            "Keeps the alignment and levels. Verify the whole railhead-to-underside assembly, "
            "including fixings, joints and brackets, at each close pass.",
            8,
        ),
        "pitch": cassette_preset(
            "95 mm pitch · steeper grade",
            "Keeps the oval footprint. Three laps now rise 285 mm. "
            "Test haulage and braking at 2.11% on R600 with the intended train.",
            standard_stack,
            grade=steeper_grade,
            route=analyse(upper, "cassette", reference, grade=steeper_grade),
        ),
        "longer": cassette_preset(
            "95 mm pitch · longer oval",
            "Adds 125 mm towards the north and retains the 2% grade. "
            "The entry lead reaches farther over the core, where the clearance now limits.",
            standard_stack,
            lap_run=longer_run,
            route=analyse(upper, "cassette", reference, lap_run=longer_run),
        ),
    }
    required = DEFAULTS["stock_mm"] + DEFAULTS["reserve_mm"]
    for name, preset in presets.items():
        route = preset.get("route", original)
        core_drop = route["core"][0][3] - route["core"][-1][3]
        lower_easement_drop = (HOLD + EASING / 2) * preset["grade_percent"] / 100
        if (
            route["upper_board"]
            or route["mouth"] != original["mouth"]
            or route["lower_stage_start"] != original["lower_stage_start"]
            or route["lower_stage_end"] != original["lower_stage_end"]
            or abs(core_drop - preset["rise_mm"]) > 0.001
            or abs(route["core"][-1][2] - preset["core_run_mm"]) > 0.001
            or abs(route["lower"][-1][3] - (route["mouth"] - core_drop - lower_easement_drop))
            > 0.001
        ):
            raise ValueError(f"The {name} cassette preset misses a reviewed landing or profile")
        shelf = -max(band["max_z"] for band in route["board"]) - DEFAULTS["board_mm"]
        new_deck = min(pair["pitch"] for pair in route["local"].values()) - preset["stack_mm"]
        if name != "original" and min(shelf, new_deck) - required < 5:
            raise ValueError(f"The {name} cassette preset must provide at least 5 mm trial margin")
    return presets


def check_drawer_supports(access: dict, supports: dict) -> None:
    drawer = access["drawer"]
    tray = drawer["open_polygon"]
    tray_east = max(x for x, _ in tray)
    south, north = sorted(
        point[1] for point in (access["staging"]["start"], access["staging"]["end"])
    )
    candidates = []
    for support in (*supports["supports"], *supports["feed_supports"]):
        box = support["footprint"]
        if min(y for _, y in box) <= north and max(y for _, y in box) >= south:
            candidates.append((min(x for x, _ in box), support["id"]))
    if not candidates:
        raise ValueError("The support reservation is missing from the drawer access check")
    support_face, support_id = min(candidates)
    gap = min(tray_east + drawer["corridor_mm"], support_face) - tray_east
    if gap <= 0 or gap >= drawer["corridor_mm"]:
        raise ValueError("The trial should clear the feet with less space than to the oval alone")
    drawer["support_face_mm"] = support_face
    drawer["limiting_support"] = support_id
    drawer["with_support_corridor_mm"] = gap


def build_study() -> dict:
    from maryport_circular_access import circle_access, dual_course
    from maryport_circular_drawer import drawer_trial
    from maryport_circular_routes import single_courses
    from maryport_se_helix_access import rectangle
    from maryport_se_helix_supports import shapes_overlap

    reference = accepted_reference()
    feed = RAW_STAGE + EASING + UPPER_HOLD
    cassette_upper = [Line(pt(1450, MOUTH.y + feed, -pi / 2), feed)]
    options = {
        "cassette": analyse(cassette_upper, "cassette", reference),
        "live": analyse(live_lead(reference.tracks), "live", reference),
        "wall": analyse(wall_lead(), "wall", reference),
    }
    validate_trial(options)
    trial = {
        "source": R13_SHA256,
        "mouth": [MOUTH.x, MOUTH.y],
        "shape": [1300, 1300 + TANGENT],
        "core_rise": 270,
        "core_run": 3 * RUN,
        "grade": 100 * GRADE,
        "lower_hold": HOLD,
        "lower_stage_usable": USABLE_STAGE,
        "trial_consist": TRAIN,
        "stage_allowance": STAGE_ALLOWANCE,
        "defaults": DEFAULTS,
        "clearance_model": {"stock_half": STOCK_HALF, "deck_half": DECK_HALF, "sample_step": STEP},
        "options": options,
        "cassette_options": cassette_variants(cassette_upper, reference, options["cassette"]),
        "features": {key: compact(reference.features[key]) for key in FEATURES_TO_DRAW},
        "tracks": {key: compact(path) for key, path in reference.tracks.items()},
    }
    supports = support_study(trial)
    access = access_study(trial, fascia=reference.features["FASCIA"])
    check_drawer_supports(access, supports)
    trial["support_study"] = supports
    trial["access_study"] = access
    circles = single_courses(reference)
    circles["dual"] = dual_course(reference)
    for course in circles.values():
        course["access"] = circle_access(trial, course, reference.features["FASCIA"])
        for stage in course["access"]["staging"]:
            x, south = stage["start"]
            _, north = stage["end"]
            if shapes_overlap(
                rectangle(x - STOCK_HALF, x + STOCK_HALF, south, north),
                reference.features["NE-DOOR-SWING"],
            ):
                stage["door_sweep_overlap"] = True
                stage["reach_fits"] = False
        course["drawer"] = drawer_trial(course, trial, reference.features["FASCIA"])
    trial["circular_study"] = circles
    return trial


def checker_html(trial: dict) -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("@DATA@") != 1:
        raise ValueError("The checker template must contain exactly one embedded-data placeholder")
    payload = json.dumps(trial, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    return template.replace("@DATA@", payload + "\n")


def main() -> None:
    from maryport_se_helix_drawing import circular_access_svg, study_svg, support_access_svg

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed study assets")
    args = parser.parse_args()
    trial = build_study()
    for name, content in (
        ("maryport-se-helix.html", checker_html(trial)),
        ("maryport-se-helix.svg", study_svg(trial)),
        ("maryport-se-helix-access.svg", support_access_svg(trial)),
        ("maryport-se-circular-access.svg", circular_access_svg(trial)),
    ):
        output = ASSETS / name
        if args.check:
            if not output.is_file() or output.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with playbook/maryport_se_helix.py")
        else:
            output.write_text(content, encoding="utf-8")

    print(f"Maryport R13 {trial['source']}")
    for name, option in trial["options"].items():
        floor = option["lower"][-1][3]
        pitch = min(check["pitch"] for check in option["local"].values())
        clearance = pitch - DEFAULTS["stack_mm"]
        print(
            f"{name}: upper lead {option['length']:.1f} mm, mouth {option['mouth']:.1f} mm, "
            f"lower staging {floor:.1f} mm, minimum interdeck clearance {clearance:.1f} mm"
        )
    access = trial["access_study"]
    print(
        f"Longer oval staging: maximum fixed reach {access['fixed']['reach_max_mm']:.1f} mm to rail; "
        f"open tray gap to trial supports {access['drawer']['with_support_corridor_mm']:.1f} mm in plan"
    )


if __name__ == "__main__":
    main()
