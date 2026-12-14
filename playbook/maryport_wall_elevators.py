"""Screen wall-side full-train lifts below the accepted Maryport R13 shelf."""

from dataclasses import dataclass
from math import ceil, sqrt

from maryport_se_helix import STAGE_ALLOWANCE, STOCK_HALF, TRAIN, XY, Reference, segment_distance_sq
from maryport_se_helix_access import REACH_TRIAL
from maryport_se_helix_supports import edges, inside, separation
from maryport_train_elevator import (
    DECK_WIDTH,
    DEFAULTS,
    END_RESERVE,
    GUIDE_WIDTH,
    LEVELS,
    Box,
    door_gap,
    footprint,
    vertical_clearance,
)

JOINT_GAP_MM = 1
REACH_STEP_MM = 5


@dataclass(frozen=True)
class WallLift:
    id: str
    title: str
    wall: str
    x: float
    south: float
    berth_length: float
    expected_reach_fit: bool
    summary: str


CASES = (
    WallLift(
        "west-lift",
        "West wall · full-length lift",
        "West",
        382,
        483,
        1280,
        True,
        "Two fixed roads stack at the north end. Load stock in place under the shelf. "
        "The train reverses off the lift.",
    ),
    WallLift(
        "east-lift",
        "East wall · full-length lift",
        "East",
        2450,
        310,
        1280,
        False,
        "The lift and fixed roads fit under the shelf. Reach to the south end of the tray "
        "exceeds the trial limit.",
    ),
    WallLift(
        "east-short-lift",
        "East wall · shorter lift and berths",
        "East",
        2435,
        375,
        1240,
        True,
        "Shorter lift and fixed roads keep the south end within reach. The reference train "
        "has less space beyond the stopping allowance.",
    ),
)


def opening_reach(x: float, south: float, north: float, fascia: list[XY]) -> float:
    """Bound the greatest plan reach to the rail from the accepted fascia."""
    intervals = ceil((north - south) / REACH_STEP_MM)
    step = (north - south) / intervals
    outline = list(edges(fascia))
    worst_sample = max(
        min(segment_distance_sq((x, south + step * i), a, b) for a, b in outline)
        for i in range(intervals + 1)
    )
    # Distance to the fascia can increase by at most half the sample interval.
    return sqrt(worst_sample) + step / 2


def shelf_gap(box: Box, board: list[XY]) -> float:
    """Positive only if the complete rectangle is strictly within the fixed board."""
    polygon = box.polygon
    if not all(inside(point, board) for point in polygon):
        return 0
    return separation(polygon, [*board, board[0]])


def wall_lift(case: WallLift, reference: Reference) -> dict:
    dock = case.south + case.berth_length
    stage_south = dock + JOINT_GAP_MM
    stage_north = stage_south + case.berth_length
    guide = footprint(case.x, GUIDE_WIDTH, case.south, dock)
    deck = footprint(case.x, DECK_WIDTH, case.south, dock)
    stage = footprint(case.x, DECK_WIDTH, stage_south, stage_north)
    board = reference.features["FIXED-BOARD"]
    fascia = reference.features["FASCIA"]
    door = reference.features["NE-DOOR-SWING"]

    board_clearance = min(shelf_gap(guide, board), shelf_gap(stage, board))
    fascia_clearance = min(
        separation(part.polygon, [*fascia, fascia[0]]) for part in (guide, stage)
    )
    door_clearance = min(door_gap(part.polygon, door) for part in (guide, stage))
    rail_reach = max(
        opening_reach(case.x, case.south, dock, fascia),
        opening_reach(case.x, stage_south, stage_north, fascia),
    )
    far_stock_reach = rail_reach + STOCK_HALF
    usable = case.berth_length - 2 * END_RESERVE
    spare = usable - TRAIN - STAGE_ALLOWANCE
    vertical = vertical_clearance(DEFAULTS["board_mm"])
    headroom = vertical["upper_margin_mm"]
    door_safe = door_clearance > 0
    well_clear = board_clearance > 0 and fascia_clearance > 0
    within_reach = far_stock_reach <= REACH_TRIAL
    if not (door_safe and well_clear) or spare <= 0 or headroom <= 0:
        raise ValueError(
            f"Maryport wall lift {case.id} has lost its nominal shelf, door or train fit"
        )
    if within_reach != case.expected_reach_fit:
        raise ValueError(
            f"Maryport wall lift {case.id} no longer reproduces its trial reach result"
        )

    return {
        "id": case.id,
        "title": case.title,
        "family": "elevator",
        "wall": case.wall,
        "status": "conditional" if within_reach else "fails",
        "summary": case.summary,
        "checks": [
            {
                "label": "Viewing well",
                "value": f"0 mm intrusion · {fascia_clearance:.1f} mm to accepted fascia"
                if well_clear
                else "Footprint crosses or touches the accepted shelf boundary",
                "result": "pass" if well_clear else "fail",
            },
            {
                "label": "Fixed board and door",
                "value": f"{board_clearance:.1f} mm inside fixed board edge · "
                f"{door_clearance:.1f} mm to door sweep in plan",
                "result": "pass" if board_clearance > 0 and door_safe else "fail",
            },
            {
                "label": "Train and stop allowance",
                "value": f"{usable:,.0f} mm usable · {spare:+.1f} mm after the reference train "
                f"and {STAGE_ALLOWANCE:.0f} mm stop allowance",
                "result": "pass" if spare >= 0 else "fail",
            },
            {
                "label": "Shelf at upper stop",
                "value": f"{headroom:+.0f} mm over the stock allowance with a "
                f"{DEFAULTS['board_mm']:.0f} mm R13 underside depth",
                "result": "pass" if headroom >= 0 else "fail",
            },
            {
                "label": "Travel and lower staging",
                "value": f"{LEVELS['travel_mm']} mm travel · "
                f"{vertical['under_upper_stage_mm']:.0f} mm below upper road underside",
                "result": "pass",
            },
            {
                "label": "Recovery from fascia",
                "value": f"Up to {rail_reach:.1f} mm to rail · {far_stock_reach:.1f} mm to "
                f"the far side of stock against a {REACH_TRIAL:.0f} mm plan trial",
                "result": "pass" if within_reach else "fail",
            },
            {
                "label": "Loading and support",
                "value": "Fixed roads at both levels. Confirm in-place loading and stock recovery, "
                "brackets, guides and existing legs. Connection to R13 is open.",
                "result": "review",
            },
        ],
        "shapes": [
            {
                "kind": "guide",
                "label": "Lift guide envelope",
                "points": guide.polygon,
                "closed": True,
            },
            {"kind": "deck", "label": "Moving lift tray", "points": deck.polygon, "closed": True},
            {
                "kind": "staging",
                "label": "Stacked fixed roads",
                "points": stage.polygon,
                "closed": True,
            },
            {
                "kind": "rail",
                "label": "Tray rail centreline",
                "points": [(case.x, case.south), (case.x, dock)],
                "closed": False,
            },
            {
                "kind": "rail",
                "label": "Upper and lower rail centreline",
                "points": [(case.x, stage_south), (case.x, stage_north)],
                "closed": False,
            },
        ],
    }


def elevator_options(reference: Reference) -> list[dict]:
    """Retain one blocked access trial beside the two workable plan screens."""
    return [wall_lift(case, reference) for case in CASES]
