"""Screen double access from the Maryport East mains to the single coastal road."""

from dataclasses import dataclass
from itertools import pairwise
from math import asin, atan2, cos, degrees, hypot, pi, sin, sqrt

from maryport_class37_scene import (
    COAST_RADIUS,
    END_RESERVE_MM,
    HORNBY_MK3_MM,
    LONG_TRAIN_MM,
    STOP_MM,
    coach_band,
    coast_x,
)
from maryport_coastal_shelf import (
    NORTH,
    NORTH_FULL,
    OLD_FASCIA_X,
    SECTION_Y,
    SOUTH,
    SOUTH_FULL,
    coastal_shelf_option,
    new_fascia_x,
)
from maryport_east_lift_connection import DOWN_X, UP_X, accepted_tangent, check, distance, shape
from maryport_se_helix import RADIUS, XY, Reference, compact
from maryport_se_helix_supports import inside
from maryport_train_elevator import footprint

from railway_track_planner.geometry import Arc, Curve, Line, Point, Pose, angle_delta

CURVE_STOCK_HALF_MM = coach_band(RADIUS)
TRAY_LENGTH_MM = LONG_TRAIN_MM + STOP_MM + 2 * END_RESERVE_MM
TRAY_WIDTH_MM = 100
TRAY_SOUTH = 1055
WALLWARD_SHIFT_MM = 20
STEP_MM = 2
OUTLINE_TOLERANCE_MM = 0.02


@dataclass(frozen=True)
class Lead:
    end: str
    points: list[XY]
    straight_mm: float
    crossing: XY
    crossing_angle: float


def fixed_east_pose(track: list[XY], y: float, northbound: bool) -> Pose:
    """Interpolate the eastmost accepted chord and its bearing at the given station."""
    a, b = max(
        ((a, b) for a, b in pairwise(track) if min(a[1], b[1]) <= y < max(a[1], b[1])),
        key=lambda pair: pair[0][0] + pair[1][0],
    )
    slope = (b[0] - a[0]) / (b[1] - a[1])
    heading = atan2(1, slope) + (0 if northbound else pi)
    return Pose(Point(a[0] + (y - a[1]) * slope, y), heading)


def coast_pose(y: float, northbound: bool) -> Pose:
    """Use the wallward arc of the 500 mm single coastal study."""
    dy = y - SECTION_Y
    dx = sqrt(COAST_RADIUS**2 - dy**2)
    return Pose(
        Point(coast_x(y), y),
        atan2(dx, dy) + (0 if northbound else pi),
    )


def opposed_curves(
    start: Pose, finish: Pose, direction: int, minimum_straight: float
) -> tuple[Arc, Line, Arc]:
    """Fit tangent R600 reverse curves with the requested separating straight."""
    a = Point(
        start.x - direction * RADIUS * sin(start.heading),
        start.y + direction * RADIUS * cos(start.heading),
    )
    b = Point(
        finish.x + direction * RADIUS * sin(finish.heading),
        finish.y - direction * RADIUS * cos(finish.heading),
    )
    dx, dy = b.x - a.x, b.y - a.y
    centres = hypot(dx, dy)
    if centres <= 2 * RADIUS:
        raise ValueError("The curved branch circles do not admit an internal tangent")
    middle = atan2(dy, dx) + direction * asin(2 * RADIUS / centres)
    first_angle = direction * angle_delta(middle, start.heading)
    final_angle = -direction * angle_delta(finish.heading, middle)
    length = sqrt(centres**2 - 4 * RADIUS**2)
    if min(first_angle, final_angle) <= 0 or length < minimum_straight:
        raise ValueError("The branch loses its required straight between opposing curves")
    first = Arc(start, RADIUS * first_angle, direction / RADIUS)
    straight = Line(first.end, length)
    last = Arc(straight.end, RADIUS * final_angle, -direction / RADIUS)
    if (
        last.end.point.distance_to(finish.point) > 1e-6
        or abs(angle_delta(last.end.heading, finish.heading)) > 1e-7
    ):
        raise ValueError("The direct lead must match the coastal bearing")
    return first, straight, last


def centreline(curves: tuple[Curve, ...]) -> list[XY]:
    road = [(curves[0].start.x, curves[0].start.y)]
    for curve in curves:
        road.extend((point.x, point.y) for point in curve.sample(STEP_MM)[1:])
    return road


def down_lead(reference: Reference, toe_y: float, join_y: float) -> Lead:
    northbound = toe_y < join_y
    start = fixed_east_pose(reference.tracks["DOWN"], toe_y, northbound)
    curves = opposed_curves(
        start, coast_pose(join_y, northbound), 1 if northbound else -1, HORNBY_MK3_MM
    )
    road = centreline(curves)
    up = reference.tracks["UP"]
    if any((b[1] - a[1]) * (join_y - toe_y) <= 0 for a, b in pairwise(road)):
        raise ValueError("The lead reverses its direction along the east shelf")

    crossovers = []
    for a, b in pairwise(road):
        d0 = a[0] - fixed_east_pose(up, a[1], northbound).x
        d1 = b[0] - fixed_east_pose(up, b[1], northbound).x
        if d0 >= 0 > d1:
            fraction = d0 / (d0 - d1)
            y = a[1] + fraction * (b[1] - a[1])
            host = fixed_east_pose(up, y, northbound)
            heading = atan2(b[1] - a[1], b[0] - a[0])
            crossing_angle = abs(angle_delta(2 * heading, 2 * host.heading)) / 2
            crossovers.append(((host.x, y), degrees(crossing_angle)))
    if len(crossovers) != 1:
        raise ValueError("The direct Down lead must cross the fixed Up centreline once")
    crossing, angle = crossovers[0]
    return Lead(
        "South" if northbound else "North",
        road,
        curves[1].length,
        crossing,
        angle,
    )


def proposed_board(points: list[XY]) -> list[XY]:
    """Read the frozen shelf with the 50 mm coastal strip attached in the proposal."""
    revised = []
    for a, b in pairwise(points):
        x, y = a
        if x == OLD_FASCIA_X and b[0] == OLD_FASCIA_X:
            taper_points = sorted(
                (
                    yy
                    for yy in (SOUTH, SOUTH_FULL, NORTH_FULL, NORTH)
                    if min(y, b[1]) < yy < max(y, b[1])
                ),
                reverse=y > b[1],
            )
            revised.extend(
                (new_fascia_x(yy) if SOUTH <= yy <= NORTH else x, yy) for yy in (y, *taper_points)
            )
        else:
            revised.append(a)
    return [*revised, revised[0]]


def stock_clearance(road: list[XY], outline: list[XY]) -> float:
    """Sample the stock half-envelope against an outline, allowing for the sample pitch."""
    return (
        min(distance(point, outline) for point in road)
        - CURVE_STOCK_HALF_MM
        - STEP_MM / 2
        - OUTLINE_TOLERANCE_MM
    )


def tray_deficit(road: list[XY], tray_outline: list[XY]) -> float:
    """Measure how far the trial stock band reaches into the tray reservation."""
    # Signed separation is negative when the centreline itself enters the reservation.
    closest = min((-1 if inside(p, tray_outline) else 1) * distance(p, tray_outline) for p in road)
    return CURVE_STOCK_HALF_MM - closest


def previous_up_leads(reference: Reference) -> list[dict]:
    """Overlay the prior Up-only comparison geometry without changing the route records."""
    up = reference.tracks["UP"]
    shapes = []
    for toe, join, northbound, caption in (
        (400, 1360, True, "South Up-only approach from prior junction trial"),
        (2856, 1870, False, "North Up-only approach from prior junction trial"),
    ):
        start = fixed_east_pose(up, toe, northbound)
        # The previous junction study used a 260 mm trial straight. It is shown
        # here as context and is not reclassified as a full Mk3 fit.
        curves = opposed_curves(start, coast_pose(join, northbound), 1 if northbound else -1, 260)
        shapes.append(shape("approach", caption, compact(centreline(curves))))
    return shapes


def rail_x_at(road: list[XY], y: float) -> float:
    a, b = next((a, b) for a, b in pairwise(road) if min(a[1], b[1]) <= y <= max(a[1], b[1]))
    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])


def double_option(reference: Reference) -> dict:
    option = coastal_shelf_option(reference, single=True)
    north = down_lead(reference, toe_y=2890, join_y=1780)
    south = down_lead(reference, toe_y=275, join_y=1320)
    extreme = down_lead(reference, toe_y=2920, join_y=1810)
    board = compact(proposed_board(reference.features["FIXED-BOARD"]), OUTLINE_TOLERANCE_MM)
    door = compact(reference.features["NE-DOOR-SWING"], OUTLINE_TOLERANCE_MM)
    tray_x = (UP_X + DOWN_X) / 2
    tray_north = TRAY_SOUTH + TRAY_LENGTH_MM
    tray = footprint(tray_x, TRAY_WIDTH_MM, TRAY_SOUTH, tray_north)
    shifted = footprint(tray_x + WALLWARD_SHIFT_MM, TRAY_WIDTH_MM, TRAY_SOUTH, tray_north)
    tray_boundary = [*tray.polygon, tray.polygon[0]]
    shifted_boundary = [*shifted.polygon, shifted.polygon[0]]
    north_shortfall = tray_deficit(north.points, tray_boundary)
    shifted_shortfall = tray_deficit(north.points, shifted_boundary)
    extreme_shelf = stock_clearance(extreme.points, board)
    south_shelf = stock_clearance(south.points, board)
    south_tray = -tray_deficit(south.points, tray_boundary) - STEP_MM / 2 - OUTLINE_TOLERANCE_MM
    south_door = stock_clearance(south.points, door)
    north_shelf = stock_clearance(north.points, board)
    north_door = stock_clearance(north.points, door)
    if (
        min(
            south_shelf,
            south_tray,
            south_door,
            north_shelf,
            north_door,
            north_shortfall,
            shifted_shortfall,
        )
        <= 0
        or extreme_shelf >= 0
        or not all(inside(p, board) for p in (*south.points, *north.points))
    ):
        raise ValueError("Expected an individual south lead and the two documented north failures")

    datums = [
        accepted_tangent(reference.tracks[key], x) for key, x in (("UP", UP_X), ("DOWN", DOWN_X))
    ]
    shared = min(last[1] for _, last, _ in datums) - max(first[1] for _, _, first in datums)
    usable = TRAY_LENGTH_MM - 2 * END_RESERVE_MM
    previous_usable = 1240 - 2 * END_RESERVE_MM
    older_shortfall = LONG_TRAIN_MM + STOP_MM - previous_usable
    face_shift = rail_x_at(north.points, tray_north) + CURVE_STOCK_HALF_MM - tray.west
    arc_start, arc_finish = coast_pose(1320, True), coast_pose(1870, True)
    arc_length = COAST_RADIUS * angle_delta(arc_start.heading, arc_finish.heading)
    main_scenic = Arc(arc_start, arc_length, -1 / COAST_RADIUS)

    option.update(
        id="east-class37-double",
        title="Class 37 + three Mk3s · double-access junction trial",
        status="fails",
        summary=(
            "Keep two roads on a 1,270 mm lift and a single coastal line in front of the cliff. "
            "A direct branch from Down would have to cross Up on fixed track. "
            "The north lead fouls the tray even with a 20 mm wallward allowance."
        ),
        checks=[
            check(
                "Class 37 and three Mk3s",
                f"{TRAY_LENGTH_MM:,} mm raw and {usable:,} mm usable per road. The long "
                f"{LONG_TRAIN_MM:,} mm consist plus {STOP_MM:.0f} mm stopping allowance "
                f"uses all of it. The previous 1,240 mm tray misses by {older_shortfall:.0f} mm.",
                "pass",
            ),
            check(
                "Fixed east tangent",
                f"{shared:,.1f} mm shared tangent leaves {shared - TRAY_LENGTH_MM:.1f} mm "
                "total beyond the long tray. End junctions must occupy the curved approaches.",
            ),
            check(
                "North Down lead",
                f"R600 curves with a {north.straight_mm:.0f} mm straight cross Up at y = "
                f"{north.crossing[1]:,.1f} mm. The branch stock band overlaps the lift by about "
                f"{north_shortfall:.1f} mm. A favourable {WALLWARD_SHIFT_MM} mm tray shift still "
                f"leaves about {shifted_shortfall:.1f} mm overlap before designing its approaches.",
                "fail",
            ),
            check(
                "Wallward move",
                f"The fixed lead needs about {face_shift:.0f} mm more lateral tray clearance "
                "at the north end face alone. A larger move would require its own wall, "
                "guide-frame and transition checks.",
            ),
            check(
                "North fixed shelf and door",
                f"The y = 2,890 mm toe trial leaves {north_shelf:.1f} mm to the shelf edge and "
                f"{north_door:.1f} mm to the door sweep. Moving the toe to y = 2,920 mm fouls "
                f"the shelf edge by at least {-extreme_shelf - STEP_MM - 2 * OUTLINE_TOLERANCE_MM:.1f} mm.",
                "fail",
            ),
            check(
                "South Down lead",
                f"An individual R600 lead with a {south.straight_mm:.0f} mm straight clears the tray by "
                f"{south_tray:.1f} mm. It crosses Up at y = {south.crossing[1]:,.1f} mm at "
                f"{south.crossing_angle:.1f} degrees. The diamond and its merge into the coast "
                "still need a compatible turnout layout.",
            ),
            check(
                "Scenic route and operation",
                "Keep the single road in front of the cliff. The turnout leads shown are a geometry "
                "screen. A continuous double-access route is unavailable with the north conflict.",
            ),
        ],
        shapes=[
            *(item for item in option["shapes"] if item["kind"] == "shelf-extension"),
            shape("deck", "Trial 1,270 mm twin moving tray", tray.polygon, True),
            shape("cliff", "Central scenic cliff reservation", [(2485, 1200), (2485, 2030)]),
            shape("coastal-rail", "Single coastal line", compact(centreline((main_scenic,)))),
            *previous_up_leads(reference),
            *(
                shape("turnout", f"{lead.end} Down lead trial crossing Up", compact(lead.points))
                for lead in (north, south)
            ),
            *(
                shape("rail", f"Trial {name} lift rail", [(x, TRAY_SOUTH), (x, tray_north)])
                for name, x in (("Up", UP_X), ("Down", DOWN_X))
            ),
        ],
        trainFit={"train_mm": LONG_TRAIN_MM, "usable_mm": usable, "stop_mm": STOP_MM},
        detailViews=[
            {"id": "north", "label": "North conflict", "bounds": [2250, 1800, 2750, 3025]},
            {"id": "south", "label": "South lead", "bounds": [2040, 240, 2750, 1475]},
        ],
        levelNote="The two proposed lift roads stop both mains while travelling. Neither northern coastal lead has gained a tested double-access throat.",
    )
    return option
