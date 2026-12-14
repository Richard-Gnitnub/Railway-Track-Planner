"""Screen a local east shelf widening against accepted Maryport R13."""

from math import asin, ceil, cos, floor, isclose, sin

from maryport_east_lift_connection import (
    DOWN_X,
    TRAY_LENGTH,
    TRAY_SOUTH,
    UP_X,
    accepted_tangent,
    check,
    distance,
    level_pair,
    shape,
)
from maryport_se_helix import STAGE_ALLOWANCE, STOCK_HALF, TRAIN, XY, Reference, compact
from maryport_se_helix_access import REACH_TRIAL, fascia_crossings
from maryport_se_helix_supports import inside
from maryport_train_elevator import DECK_WIDTH, END_RESERVE, GUIDE_WIDTH, door_gap, footprint
from maryport_wall_elevators import shelf_gap

OLD_FASCIA_X = 2300
NEW_FASCIA_X = 2250
SOUTH = 925
SOUTH_FULL = 1050
NORTH_FULL = 2325
NORTH = 2450
SECTION_Y = 1695
COAST_NEAR_X = 2350
COAST_CENTRES = 60
COAST_HALF_SPAN = 700
COAST_BOW = 25
CLIFF_X = 2485
LOWER_RAILHEAD = -400
SAMPLE_STEP = 5
OUTLINE_TOLERANCE = 0.02


def new_fascia_x(y: float) -> float:
    """Return the trial east fascia through the widened span and its tapers."""
    fraction = min(1, (y - SOUTH) / (SOUTH_FULL - SOUTH), (NORTH - y) / (NORTH - NORTH_FULL))
    return OLD_FASCIA_X - (OLD_FASCIA_X - NEW_FASCIA_X) * fraction


def viewing_widths(fascia: list[XY], board: list[XY]) -> tuple[float, float, float]:
    """Screen the attachment line and compute the minimum clear east-west section."""
    stations = sorted(
        {
            SOUTH,
            SOUTH_FULL,
            SECTION_Y,
            NORTH_FULL,
            NORTH,
            *(y for _, y in fascia if SOUTH < y < NORTH),
            *(y for _, y in board if SOUTH < y < NORTH),
        }
    )
    accepted = []
    proposal = []
    section_width = 0.0
    for y in stations:
        west, east = fascia_crossings(fascia, y)
        if not isclose(east, OLD_FASCIA_X, abs_tol=1e-7) or not inside((east + 0.1, y), board):
            raise ValueError("The extension must meet the straight R13 fixed shelf")
        accepted.append(east - west)
        proposal.append(new_fascia_x(y) - west)
        if y == SECTION_Y:
            section_width = east - west
    return min(accepted), min(proposal), section_width


def coastal_pair() -> tuple[float, list[XY], list[XY]]:
    """Use concentric arcs so the outer pair has exactly 60 mm normal spacing."""
    radius = (COAST_HALF_SPAN**2 + COAST_BOW**2) / (2 * COAST_BOW)
    half_angle = asin(COAST_HALF_SPAN / radius)
    intervals = 2 * ceil(radius * half_angle / SAMPLE_STEP)
    angles = [(2 * index / intervals - 1) * half_angle for index in range(intervals + 1)]
    centre_x = COAST_NEAR_X + radius
    near = [(centre_x - radius * cos(angle), SECTION_Y + radius * sin(angle)) for angle in angles]
    far_radius = radius - COAST_CENTRES
    far = [
        (centre_x - far_radius * cos(angle), SECTION_Y + far_radius * sin(angle))
        for angle in angles
    ]
    return far_radius, near, far


def coastal_shelf_option(reference: Reference, *, single: bool = False) -> dict:
    board, fascia, door, room = (
        reference.features[key] for key in ("FIXED-BOARD", "FASCIA", "NE-DOOR-SWING", "ROOM")
    )
    wall_x = max(x for x, _ in room)
    extension = [
        (OLD_FASCIA_X, SOUTH),
        (NEW_FASCIA_X, SOUTH_FULL),
        (NEW_FASCIA_X, NORTH_FULL),
        (OLD_FASCIA_X, NORTH),
    ]
    old_width, new_width, old_section = viewing_widths(fascia, board)
    widened = OLD_FASCIA_X - NEW_FASCIA_X
    extension_door_gap = door_gap(extension, door)

    tray_north = TRAY_SOUTH + TRAY_LENGTH
    tangents = [
        accepted_tangent(reference.tracks[name], x) for name, x in (("UP", UP_X), ("DOWN", DOWN_X))
    ]
    common_south = max(south[1] for _, _, south in tangents)
    common_north = min(north[1] for _, north, _ in tangents)
    tray_centre = (UP_X + DOWN_X) / 2
    tray = footprint(tray_centre, DECK_WIDTH, TRAY_SOUTH, tray_north)
    frame = footprint(tray_centre, GUIDE_WIDTH, TRAY_SOUTH, tray_north)
    shared_tangent = common_north - common_south
    unused_tangent = shared_tangent - TRAY_LENGTH
    usable = TRAY_LENGTH - 2 * END_RESERVE
    spare = usable - TRAIN - STAGE_ALLOWANCE
    far_stock_reach = DOWN_X + STOCK_HALF - NEW_FASCIA_X

    minimum_radius, near, far = coastal_pair()
    coastal_xs = (
        [COAST_NEAR_X + COAST_CENTRES] if single else [COAST_NEAR_X, COAST_NEAR_X + COAST_CENTRES]
    )
    coastal_roads = [far] if single else [near, far]
    board_outline = compact(board, OUTLINE_TOLERANCE)
    rail_margin = (
        min(distance(point, board_outline) for road in coastal_roads for point in road)
        - SAMPLE_STEP / 2
        - OUTLINE_TOLERANCE
        - STOCK_HALF
    )
    cliff_margin = CLIFF_X - max(x for x, _ in far) - STOCK_HALF
    shore = min(coastal_xs) - NEW_FASCIA_X - STOCK_HALF
    coast_spacing_margin = COAST_CENTRES - 2 * STOCK_HALF
    if (
        min(
            extension_door_gap,
            spare,
            rail_margin,
            cliff_margin,
            shelf_gap(frame, board),
        )
        <= 0
        or (not single and coast_spacing_margin <= 0)
        or not all(inside(road[0], board) for road in coastal_roads)
        or not common_south < TRAY_SOUTH < tray_north < common_north
        or far_stock_reach <= REACH_TRIAL
    ):
        raise ValueError("The coastal study lost an expected clearance or recovery constraint")

    coast_width = (
        f"At least {floor(cliff_margin)} mm to the cliff sightline. At y = {SECTION_Y} mm the shore strip "
        f"outside the stock envelope is {shore:.0f} mm, up from {shore - widened:.0f} mm with the accepted edge."
    )
    remaining_tangent = f"Only {unused_tangent:.1f} mm of shared tangent remains outside the tray. "
    if single:
        extent_check = check(
            "Visible coastal single line",
            f"Wallward scenic track · minimum nominal radius {minimum_radius:,.0f} mm. {coast_width}",
            "pass",
        )
        junction_check = check(
            "Single coastal line and junctions",
            remaining_tangent
            + "Fit the merges at both ends and protect the single coastal line for one train at a time. "
            "Opposing trains cannot pass there. Each end may still need a crossover or crossing.",
        )
        road_labels = ["Single coastal road, study arc ending before both throats"]
        scenery = "The visible single line leaves a wider shore strip in front of the fixed cliff. "
    else:
        extent_check = check(
            "Visible coastal pair",
            f"{COAST_CENTRES} mm track centres · minimum nominal radius {minimum_radius:,.0f} mm · "
            f"{coast_spacing_margin:.0f} mm between trial stock envelopes. {coast_width}",
            "pass",
        )
        junction_check = check(
            "Junctions and continued scenic running",
            remaining_tangent
            + "Fit and prove both throats beyond the tray. A separately connected coastal pair could stay in use when the lift is down.",
        )
        road_labels = [
            "Coastal near road, study arc ending before both throats",
            "Coastal far road, study arc ending before both throats",
        ]
        scenery = "The curved visible pair runs in front of the fixed cliff. "

    return {
        "id": "east-coastal-shelf-500-single" if single else "east-coastal-shelf-500",
        "title": "East coast · single track, 500 mm shelf"
        if single
        else "East coast · double track, 500 mm shelf",
        "family": "coastal",
        "wall": "East",
        "status": "conditional",
        "summary": (
            "Widen the straight east shelf by 50 mm for the shore and sea wall. "
            + scenery
            + "The hidden level lift uses the R13 main-line tangents. Both junction throats remain to be fitted."
        ),
        "checks": [
            check(
                "Shelf and viewing well",
                f"{wall_x - OLD_FASCIA_X:.0f} to {wall_x - NEW_FASCIA_X:.0f} mm shelf. "
                f"Viewing well {old_section:,.1f} to {old_section - widened:,.1f} mm at y = {SECTION_Y} mm. "
                f"Minimum across the changed span {old_width:,.1f} to {new_width:,.1f} mm.",
                "pass",
            ),
            check(
                "Extension and door",
                f"Widen only from y = {SOUTH:,} to {NORTH:,} mm, including both tapers. "
                f"New shelf edge is {extension_door_gap:.1f} mm from the existing door sweep in plan.",
                "pass",
            ),
            extent_check,
            check(
                "Hidden lift",
                f"{TRAY_LENGTH:,} mm tray on the {shared_tangent:,.0f} mm shared R13 tangent, at "
                f"{DOWN_X - UP_X:g} mm track centres. {usable:,} mm usable per road and {spare:.1f} mm "
                f"spare per reference train after the stopping allowance. The trial stock envelopes "
                f"overlap by {2 * STOCK_HALF - (DOWN_X - UP_X):g} mm. Confirm the stock fit for loading both roads.",
                "review",
            ),
            check(
                "Lift recovery behind the cliff",
                f"{far_stock_reach:.1f} mm perpendicular reach to far-side stock from the widened fascia "
                f"versus {REACH_TRIAL:.0f} mm in the earlier trial. Check the removable cliff cap, support frame "
                "and actual access at each dock.",
                "review",
            ),
            junction_check,
        ],
        "shapes": [
            shape(
                "shelf-extension",
                "50 mm scenic shelf extension, tapered at both ends",
                extension,
                True,
            ),
            shape("guide", "Hidden guide frame within the fixed R13 shelf", frame.polygon, True),
            shape("deck", "Twin-track moving tray", tray.polygon, True),
            shape(
                "cliff",
                "Fixed cliff sightline in front of the lift",
                [(CLIFF_X, TRAY_SOUTH), (CLIFF_X, tray_north)],
            ),
            *(
                shape("coastal-rail", label, compact(road))
                for label, road in zip(road_labels, coastal_roads, strict=True)
            ),
            shape("rail", "Hidden R13 Up on the lift", [(UP_X, TRAY_SOUTH), (UP_X, tray_north)]),
            shape(
                "rail", "Hidden R13 Down on the lift", [(DOWN_X, TRAY_SOUTH), (DOWN_X, tray_north)]
            ),
        ],
        "section": {
            "station_mm": SECTION_Y,
            "wall_x_mm": wall_x,
            "accepted_fascia_x_mm": OLD_FASCIA_X,
            "proposed_fascia_x_mm": NEW_FASCIA_X,
            "coastal_x_mm": coastal_xs,
            "lift_x_mm": [UP_X, DOWN_X],
            "cliff_x_mm": CLIFF_X,
            "stock_half_mm": STOCK_HALF,
            "lower_railhead_mm": LOWER_RAILHEAD,
        },
        "levels": level_pair(0, "Upper hidden pair", LOWER_RAILHEAD, "Lower staging trial"),
        "levelNote": "Both lift roads move as one unit. Protect the hidden approaches while the tray is away. "
        "The separate coastal route stays level.",
    }


def coastal_shelf_options(reference: Reference) -> list[dict]:
    return [coastal_shelf_option(reference), coastal_shelf_option(reference, single=True)]
