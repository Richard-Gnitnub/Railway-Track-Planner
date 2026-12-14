"""Plan a seafront and cliff between the coastal road and the Maryport lift."""

from itertools import pairwise
from math import ceil, hypot, pi, sin, sqrt

from maryport_coastal_shelf import (
    COAST_BOW,
    COAST_CENTRES,
    COAST_HALF_SPAN,
    COAST_NEAR_X,
    NEW_FASCIA_X,
    SECTION_Y,
)
from maryport_east_lift_connection import check, shape

CLASS_37_MM = 245
HORNBY_MK3_MM = 303
OXFORD_MK3A_MM = 322
COMPACT_TRAIN_MM = 1174
LONG_TRAIN_MM = 1220
STOP_MM = 20
END_RESERVE_MM = 15
COACH_BODY_MM = 305
COACH_WIDTH_MM = 36
BOGIE_PIVOTS_MM = 210
LATERAL_RESERVE_MM = 2
COAST_X = COAST_NEAR_X + COAST_CENTRES
COAST_RADIUS = (COAST_HALF_SPAN**2 + COAST_BOW**2) / (2 * COAST_BOW) - COAST_CENTRES
SCENE_FROM = 1400
SCENE_TO = 1840
CLIFF_TOE_X = 2485


def coach_band(radius: float) -> int:
    """Conservative rigid-body half-width including static throw and allowance."""
    chord = sqrt(radius**2 - (BOGIE_PIVOTS_MM / 2) ** 2)
    half_width = COACH_WIDTH_MM / 2
    inward = radius - (chord - half_width)
    outward = hypot(chord + half_width, COACH_BODY_MM / 2) - radius
    return ceil(max(inward, outward) + LATERAL_RESERVE_MM)


def coast_x(y: float) -> float:
    return COAST_X + COAST_RADIUS - sqrt(COAST_RADIUS**2 - (y - SECTION_Y) ** 2)


def sea_wall_x(y: float) -> float:
    """Leave more beach at the cove's centre and return to the harder seaward edge."""
    fraction = (y - SCENE_FROM) / (SCENE_TO - SCENE_FROM)
    return coast_x(y) - 58 + 12 * sin(pi * fraction) ** 2


def coastal_shaping() -> dict:
    """Shared section on the original scenic arc, outside the coach envelope."""
    stations = sorted({*range(SCENE_FROM, SCENE_TO + 1, 5), SECTION_Y})
    wall = [(sea_wall_x(y), y) for y in stations]
    shore = [(NEW_FASCIA_X, SCENE_FROM), *wall, (NEW_FASCIA_X, SCENE_TO)]
    band = coach_band(600)
    wall_gap = min(coast_x(y) - x for x, y in wall)
    cliff_gap = min(CLIFF_TOE_X - coast_x(y) for y in stations)
    if band != 30 or min(wall_gap, cliff_gap) <= band:
        raise ValueError("The shared coastal scene no longer clears the Mk3 trial profile")
    return {
        "shore": shore,
        "sea_wall": wall,
        "mid_wall_x_mm": round(sea_wall_x(SECTION_Y), 2),
        "mid_shore_mm": round(sea_wall_x(SECTION_Y) - NEW_FASCIA_X),
        "wall_stock_gap_mm": round(wall_gap - band),
        "coach_half_width_mm": band,
        "scenic_half_width_mm": coach_band(COAST_RADIUS),
        "cliff_x_mm": CLIFF_TOE_X,
    }


def add_scenic_preview(option: dict) -> dict:
    scene = coastal_shaping()
    rails = [
        part["points"]
        for part in option["shapes"]
        if part["kind"] in ("coastal-rail", "rail", "approach", "turnout") and not part["closed"]
    ]
    for wall_x, y in scene["sea_wall"]:
        road_xs = [
            a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
            for road in rails
            for a, b in pairwise(road)
            if min(a[1], b[1]) <= y <= max(a[1], b[1]) and a[1] != b[1]
        ]
        if not road_xs or min(road_xs) - wall_x < scene["coach_half_width_mm"]:
            raise ValueError(f"The sea wall enters the trial rail corridor for {option['id']}")
    return {
        **option,
        "shapes": [
            shape("shore", "Shingle and water below the sea wall", scene["shore"], True),
            shape("sea-wall", "Proposed sea wall below the coastal track", scene["sea_wall"]),
            *option["shapes"],
        ],
        "checks": [
            *option["checks"],
            check(
                "Seafront scenery",
                f"The central bay has about {scene['mid_shore_mm']:.0f} mm of shore to the sea wall. "
                f"The wall stays at least {scene['wall_stock_gap_mm']:.0f} mm outside the 30 mm stock screen. "
                "Shape the ends and removable cliff around the eventual throat and recovery routes.",
                "review",
            ),
        ],
        "scene": scene,
    }
