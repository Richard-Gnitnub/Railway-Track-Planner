"""Fit the two nominal Up junctions to the Maryport single coastal road."""

from dataclasses import dataclass
from itertools import pairwise
from math import atan2, dist, floor, sqrt, tan

from maryport_coastal_junction_geometry import COAST_RADIUS, Junction, coast_pose, widened_board
from maryport_coastal_junction_north import north_junction
from maryport_coastal_junction_south import south_junction
from maryport_coastal_shelf import coastal_shelf_option
from maryport_east_lift_connection import DOWN_X, UP_X, accepted_tangent, check, shape
from maryport_se_helix import (
    RADIUS,
    STAGE_ALLOWANCE,
    STATE,
    STEP,
    STOCK_HALF,
    TRAIN,
    XY,
    Reference,
    Sample,
    compact,
    sample,
    segment_distance_sq,
)
from maryport_se_helix_supports import inside
from maryport_train_elevator import END_RESERVE, footprint
from maryport_wall_elevators import shelf_gap

from railway_track_planner.geometry import Arc, angle_delta
from railway_track_planner.maryport_operations import load_operations
from railway_track_planner.model import Connection
from railway_track_planner.operations import Traversal, find_traversal_path

TRAY_SOUTH = 1055
TRAY_LENGTH = 1240
TRAY_WIDTH = 100
GAUGE = 16.5
BODY_LENGTH = 260
TOPOGRAPHY_TOLERANCE = 0.02


@dataclass(frozen=True)
class EndScreen:
    junction: Junction
    rows: list[Sample]
    witness: Sample
    ratio: float
    fixed_foul_clear: float
    stock_margin_at_tray: float
    shelf_margin: float
    door_margin: float
    down_margin: float
    tray_margin: float
    toe_to_joint: float
    separation_mm: float


def nearest_segment(point: XY, path: list[XY]) -> tuple[float, XY, XY]:
    a, b = min(pairwise(path), key=lambda edge: segment_distance_sq(point, *edge))
    return sqrt(segment_distance_sq(point, a, b)), a, b


def branch_rows(junction: Junction, up: list[XY]) -> tuple[list[Sample], float]:
    pieces = junction.pieces
    toe, join = pieces[0].start, pieces[-1].end
    a, b = up[junction.host_index : junction.host_index + 2]
    if segment_distance_sq((toe.x, toe.y), a, b) > 1e-10:
        raise ValueError(f"{junction.name} no longer meets the accepted Up centreline")
    forward_heading = atan2(b[1] - a[1], b[0] - a[0])
    coast = coast_pose(join.y, northbound=toe.y < join.y)
    if (
        abs(angle_delta(2 * toe.heading, 2 * forward_heading)) > 1e-6
        or join.point.distance_to(coast.point) > 1e-5
        or abs(angle_delta(join.heading, coast.heading)) > 1e-6
    ):
        raise ValueError(f"{junction.name} misses its accepted or coastal tangent")
    for old, new in pairwise(pieces):
        if (
            old.end.point.distance_to(new.start.point) > 1e-6
            or abs(angle_delta(old.end.heading, new.start.heading)) > 1e-6
        ):
            raise ValueError(f"{junction.name} curve pieces must join tangentially")

    turn_indexes = [i for i, curve in enumerate(pieces) if isinstance(curve, Arc)]
    shortest_between = smallest_radius = float("inf")
    for i in turn_indexes:
        curvature = pieces[i].curvature_at(0)
        smallest_radius = min(smallest_radius, 1 / abs(curvature))
    for i, j in pairwise(turn_indexes):
        if pieces[i].curvature_at(0) * pieces[j].curvature_at(0) < 0:
            shortest_between = min(shortest_between, sum(p.length for p in pieces[i + 1 : j]))
    if smallest_radius < RADIUS - 1e-6 or shortest_between < BODY_LENGTH:
        raise ValueError(f"{junction.name} loses the R600 or reverse-curve separation trial")
    return sample(list(pieces), junction.name, lambda _: 0), shortest_between


def east_x(y: float, track: list[XY]) -> float:
    return max(
        a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
        for a, b in pairwise(track)
        if min(a[1], b[1]) <= y <= max(a[1], b[1]) and a[1] != b[1]
    )


def at_y(branch: list[Sample], y: float) -> XY:
    a, b = next((a, b) for a, b in pairwise(branch) if min(a.y, b.y) <= y <= max(a.y, b.y))
    return a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y), y


def clearance(points: list[Sample], border: list[XY]) -> float:
    return (
        min(nearest_segment((row.x, row.y), border)[0] for row in points)
        - STEP / 2
        - TOPOGRAPHY_TOLERANCE
    )


def release_y(junction: Junction, rows: list[Sample], up: list[XY], gaps: list[float]) -> float:
    """Resolve the last nominal 54 mm stock contact on the analytic branch."""
    required = 2 * STOCK_HALF
    last = max(i for i, gap in enumerate(gaps) if gap < required)
    if last == len(rows) - 1:
        raise ValueError(f"{junction.name} never clears the hidden Up stock envelope")
    low, high = rows[last].station, rows[last + 1].station

    def position(station: float) -> XY:
        for piece in junction.pieces:
            if station <= piece.length:
                p = piece.pose_at(station)
                return p.x, p.y
            station -= piece.length
        raise ValueError("Stock release lies beyond the branch")

    for _ in range(24):
        middle = (low + high) / 2
        if nearest_segment(position(middle), up)[0] < required:
            low = middle
        else:
            high = middle
    return position(high)[1]


def screen(
    j: Junction, reference: Reference, expanded_shelf: list[XY], tray: list[XY]
) -> EndScreen:
    up_raw = reference.tracks["UP"]
    rows, separation = branch_rows(j, up_raw)
    if any(row.x > east_x(row.y, up_raw) + 1e-6 for row in rows):
        raise ValueError(f"{j.name} branch re-crosses the accepted Up")
    up, down, door = (
        compact(points, TOPOGRAPHY_TOLERANCE)
        for points in (up_raw, reference.tracks["DOWN"], reference.features["NE-DOOR-SWING"])
    )
    up_offsets = [nearest_segment((r.x, r.y), up)[0] for r in rows]
    frog = next(i for i, gap in enumerate(up_offsets) if gap >= GAUGE)
    before, after = rows[frog - 1], rows[frog]
    fraction = (GAUGE - up_offsets[frog - 1]) / (up_offsets[frog] - up_offsets[frog - 1])
    frog_station = before.station + fraction * (after.station - before.station)
    witness = Sample(
        before.x + fraction * (after.x - before.x),
        before.y + fraction * (after.y - before.y),
        frog_station,
        0,
        before.heading + fraction * angle_delta(after.heading, before.heading),
        j.name,
    )
    _, a, b = nearest_segment((witness.x, witness.y), up_raw)
    relative_heading = angle_delta(2 * atan2(b[1] - a[1], b[0] - a[0]), 2 * witness.heading) / 2
    ratio = 1 / tan(abs(relative_heading))

    north = rows[0].y > rows[-1].y
    lift_end = TRAY_SOUTH + TRAY_LENGTH if north else TRAY_SOUTH
    sign = 1 if north else -1
    fixed_distance = sign * (release_y(j, rows, up_raw, up_offsets) - lift_end)
    x_at_end, _ = at_y(rows, lift_end)
    stock_margin = UP_X - x_at_end - 2 * STOCK_HALF
    shelf_margin = clearance(rows, expanded_shelf) - STOCK_HALF
    door_margin = clearance(rows, door) - STOCK_HALF
    tray_margin = clearance(rows, [*tray, tray[0]]) - STOCK_HALF
    if (
        not inside((rows[0].x, rows[0].y), expanded_shelf)
        or min(shelf_margin, door_margin, tray_margin, fixed_distance, stock_margin) <= 0
        or sign * (witness.y - lift_end) <= 0
    ):
        raise ValueError(
            f"{j.name} failed plan fit: shelf {shelf_margin:.3f}, door {door_margin:.3f}, "
            f"tray {tray_margin:.3f}, fixed-side release {fixed_distance:.3f}, stock {stock_margin:.3f}"
        )
    return EndScreen(
        j,
        rows,
        witness,
        ratio,
        fixed_distance,
        stock_margin,
        shelf_margin,
        door_margin,
        clearance(rows, down) - 2 * STOCK_HALF,
        tray_margin,
        sign * (rows[0].y - lift_end),
        separation,
    )


def below(value: float) -> str:
    """Round conservative clearance down to the shown tenth of a millimetre."""
    return f"{floor(value * 10) / 10:.1f}"


def through_routes(coast_length: float, north: EndScreen, south: EndScreen) -> None:
    """Test the local turnout graph without adding routes to the accepted layout."""
    ports = {
        "north.up",
        "south.up",
        "north.coast",
        "south.coast",
        "route.north",
        "route.south",
        "north.lift",
        "south.lift",
        "lift.north",
        "lift.south",
        "north.down",
        "south.down",
    }
    links = [
        Connection("north.coast", "route.north"),
        Connection("south.coast", "route.south"),
        Connection("north.lift", "lift.north"),
        Connection("south.lift", "lift.south"),
    ]

    def configured(north_coast: bool, south_coast: bool, dock_locked: bool) -> list[Traversal]:
        traversals = [
            Traversal(
                f"{end.junction.name}.switch",
                f"{end.junction.name.lower()}.up",
                f"{end.junction.name.lower()}.{'coast' if coastal else 'lift'}",
                end.rows[-1].station if coastal else end.toe_to_joint,
            )
            for end, coastal in ((north, north_coast), (south, south_coast))
        ]
        traversals.append(Traversal("coastal.single", "route.north", "route.south", coast_length))
        if dock_locked:
            traversals.extend(
                (
                    Traversal("lift.Up", "lift.north", "lift.south", TRAY_LENGTH),
                    Traversal("lift.Down", "north.down", "south.down", TRAY_LENGTH),
                )
            )
        return traversals

    for ns, ss, locked, expected in (
        (True, True, False, True),
        (True, True, True, True),
        (True, False, True, False),
        (False, True, True, False),
        (False, False, False, False),
        (False, False, True, True),
    ):
        traversals = configured(ns, ss, locked)
        for a, b in (("north.up", "south.up"), ("south.up", "north.up")):
            result = find_traversal_path(traversals, links, ports, a, b)
            if bool(result) != expected or (
                result and result.steps[1].route != ("coastal.single" if ns else "lift.Up")
            ):
                raise ValueError("The coastal turnout graph no longer enforces the expected routes")
        if find_traversal_path(traversals, links, ports, "north.down", "south.up"):
            raise ValueError("No direct connection from Down to the coastal track is proposed")


def end_checks(end: EndScreen) -> list[dict]:
    name = end.junction.name
    toe = end.rows[0]
    return [
        check(
            f"{name} turnout fit",
            f"Toe x {toe.x:,.1f}, y {toe.y:,.1f} mm on fixed Up. "
            f"R600 with {end.separation_mm:.0f} mm between opposed curves. Gauge-separation proxy "
            f"1:{end.ratio:.1f} at {end.witness.station:.0f} mm from toe.",
            "pass",
        ),
        check(
            f"{name} stock envelope",
            f"At least {below(end.shelf_margin)} mm from the shelf edge, {below(end.tray_margin)} mm "
            f"to the tray and {below(end.down_margin)} mm to the Down stock envelope. "
            f"Nominal Up fouling release {end.fixed_foul_clear:.1f} mm before the lift joint along the wall.",
            "pass",
        ),
    ]


def approach_limits(
    reference: Reference, north: EndScreen, south: EndScreen
) -> tuple[float, float]:
    up = reference.tracks["UP"]
    operations = load_operations(STATE)
    xo3 = next(turnout.station_mm for turnout in operations.turnouts if turnout.id == "XO3-UP")
    insert_end = next(span.end_mm for span in operations.lift_out_spans if span.route == "UP.route")

    def chainage(end: EndScreen) -> float:
        index = end.junction.host_index
        return sum(dist(a, b) for a, b in pairwise(up[: index + 1])) + dist(
            up[index], (end.rows[0].x, end.rows[0].y)
        )

    return chainage(north) - insert_end, xo3 - chainage(south)


def branch_shapes(end: EndScreen) -> list[dict]:
    path = [(row.x, row.y) for row in end.rows]
    frog = end.witness
    return [
        shape("approach", f"{end.junction.name} R600 coastal branch", compact(path)),
        shape(
            "turnout",
            f"{end.junction.name} branch toe and gauge witness",
            compact(
                [(row.x, row.y) for row in end.rows if row.station < frog.station]
                + [(frog.x, frog.y)]
            ),
        ),
    ]


def coastal_junction_option(reference: Reference) -> dict:
    study = coastal_shelf_option(reference, single=True)
    shelf = compact(widened_board(reference.features["FIXED-BOARD"]), TOPOGRAPHY_TOLERANCE)
    midpoint = (UP_X + DOWN_X) / 2
    tray_north = TRAY_SOUTH + TRAY_LENGTH
    tray = footprint(midpoint, TRAY_WIDTH, TRAY_SOUTH, tray_north)
    wall_guides = footprint(2692.5, 65, TRAY_SOUTH, tray_north)
    north = screen(north_junction(reference), reference, shelf, tray.polygon)
    south = screen(south_junction(reference), reference, shelf, tray.polygon)
    door_approach, xo3_approach = approach_limits(reference, north, south)

    south_join, north_join = south.junction.pieces[-1].end, north.junction.pieces[-1].end
    coastal_start = coast_pose(south_join.y, northbound=True)
    coastal_finish = coast_pose(north_join.y, northbound=True)
    run = COAST_RADIUS * angle_delta(coastal_start.heading, coastal_finish.heading)
    coastal_arc = Arc(coastal_start, run, -1 / COAST_RADIUS)
    if coastal_arc.end.point.distance_to(coastal_finish.point) > 1e-5:
        raise ValueError("The two branches must meet the same coastal arc")
    through_routes(run, north, south)
    connection_length = sum(row.rows[-1].station for row in (north, south)) + run

    up, down = (
        accepted_tangent(reference.tracks[key], x) for key, x in (("UP", UP_X), ("DOWN", DOWN_X))
    )
    usable = TRAY_LENGTH - 2 * END_RESERVE
    spare = usable - TRAIN - STAGE_ALLOWANCE
    old = footprint(midpoint, 120, TRAY_SOUTH + 20, tray_north + 20)
    old_overlap = STOCK_HALF - min(
        nearest_segment((row.x, row.y), [*old.polygon, old.polygon[0]])[0] for row in north.rows
    )
    cliff = [(2485, 1200), (2485, 2030)]
    cliff_clearance = clearance([*south.rows, *north.rows], cliff) - STOCK_HALF
    if (
        not max(up[2][1], down[2][1]) < TRAY_SOUTH < tray_north < min(up[1][1], down[1][1])
        or min(shelf_gap(tray, shelf), shelf_gap(wall_guides, shelf), cliff_clearance, spare) <= 0
        or old_overlap <= 0
        or not 0 < door_approach < TRAIN + STAGE_ALLOWANCE
        or not 0 < xo3_approach < TRAIN + STAGE_ALLOWANCE
    ):
        raise ValueError(
            "The revised twin tray must fit and the earlier tray must foul the north branch"
        )

    study.update(
        id="east-coastal-junctions",
        title="Single coastal line · fitted north and south junctions",
        summary="Two turnout overlays on the existing Up main join the single coastal route. "
        "The revised lift tray is 100 mm wide and 20 mm farther south. Its guide reservation is on the wall side.",
        checks=[
            *end_checks(north),
            *end_checks(south),
            check(
                "Coastal route",
                f"{connection_length:,.0f} mm between Up toes via the single coastal line, in either direction. "
                "Select both coastal settings to pass while the lift is away. The Down has no direct turnout onto the coast.",
                "pass",
            ),
            check(
                "Hidden route and standing length",
                f"Both hidden mains stop at the lift when it is down or unlocked. "
                f"{usable:,} mm usable per lift road, {spare:.1f} mm after the reference train and stopping allowance.",
                "pass",
            ),
            check(
                "Earlier tray position",
                f"The previous 120 mm-wide tray at y = 1,075–2,315 mm overlaps the northern trial stock envelope "
                f"by at least {below(old_overlap)} mm in the clearance screen.",
                "fail",
            ),
            check(
                "Hold trains clear of both throats",
                "One train at a time on the coast. Set the route before the train reaches the east approach. "
                f"The north toe is only {door_approach:.0f} mm past the east door joint, and the south toe "
                f"is {xo3_approach:.0f} mm from XO3. Neither gap holds the reference train.",
            ),
            check(
                "TrackTemplate and lift support fit",
                "Fit blades, the actual V-crossings, support and access in detail. "
                "Keep guides outside the measured coastal envelope. Check stock before loading both hidden roads together.",
            ),
            check(
                "Cliff and portals",
                "The fixed cliff line fits on the central section only. Resolve the end masks and access separately. "
                "The north stock bands leave too little space for a divider at the tray joint.",
            ),
        ],
        shapes=[
            *(part for part in study["shapes"] if part["kind"] == "shelf-extension"),
            shape("guide", "Wall-side guide space reservation", wall_guides.polygon, True),
            shape("deck", "100 mm by 1,240 mm twin moving deck", tray.polygon, True),
            shape("cliff", "Central cliff line, with portal areas left open", cliff),
            shape(
                "coastal-rail",
                "Single coastal road between the junctions",
                compact([(p.x, p.y) for p in coastal_arc.sample(3)]),
            ),
            *branch_shapes(south),
            *branch_shapes(north),
            *[
                shape("rail", f"Hidden {name} rail across tray", [(x, TRAY_SOUTH), (x, tray_north)])
                for name, x in (("Up", UP_X), ("Down", DOWN_X))
            ],
        ],
        detailViews=[
            {"id": "north", "label": "North junction", "bounds": [2250, 1820, 2750, 3010]},
            {"id": "south", "label": "South junction", "bounds": [2075, 330, 2750, 1450]},
        ],
        endEvidence={
            end.junction.name.lower(): {
                "toe": (end.rows[0].x, end.rows[0].y),
                "clear_tray_mm": below(end.tray_margin),
                "clear_shelf_mm": below(end.shelf_margin),
            }
            for end in (north, south)
        },
    )
    return study
