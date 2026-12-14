"""Single-lead Minories with the former departure road as a locomotive pocket."""

from __future__ import annotations

from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, horizontal
from futers_worked import Template
from futers_yard import parallel_return, regular_crossover
from minories_geometry import (
    ARRIVAL_Y,
    DEPARTURE_Y,
    SCENE_DEPTH,
    SCENE_RADIUS,
    STAGING_LENGTH,
    STANDING_REQUIRED,
    TERMINAL_RETURN_RADIUS,
    THIRD_ROAD_Y,
)

from railway_track_planner.geometry import Point

SINGLE_LEAD_TOWARDS_PLATFORMS = (
    ("C", "XA1"),
    ("XA1", "XA2"),
    ("XA2", "P1"),
    ("XA1", "T"),
    ("T", "P2"),
    ("T", "P3"),
)
POCKET_REQUIRED = 110.0


def single_lead(templates: dict[int, Template]) -> Plan:
    """Keep three passenger berths with one shared approach."""
    if STAGING_LENGTH < STANDING_REQUIRED:
        raise ValueError("The common lead cannot stage the specified coupled train and allowance")

    xa_first = Point(150, ARRIVAL_Y)
    t_toe = Point(880, ARRIVAL_Y)
    pocket_stop, pocket_clear = 150, 260
    # Build the regular pair in a mirrored frame to use the descending XA.
    mirrored_toe, mirrored_runs = regular_crossover(
        templates[8], Point(xa_first.x, -xa_first.y), -DEPARTURE_Y
    )
    xa_second = Point(mirrored_toe.x, -mirrored_toe.y)
    crossover = tuple(
        Run(tuple(Point(p.x, -p.y) for p in run.points), run.minimum_radius)
        for run in mirrored_runs
    )
    parallel, branch = parallel_return(templates[7], t_toe, THIRD_ROAD_Y, TERMINAL_RETURN_RADIUS)

    return Plan(
        "Minories on one lead",
        "One approach for arrivals and departures, with a locomotive pocket",
        2500.0,
        SCENE_DEPTH,
        SCENE_RADIUS,
        THIRD_ROAD_Y,
        (
            horizontal(pocket_stop, 2450, DEPARTURE_Y),
            horizontal(0, 2480, ARRIVAL_Y),
            *crossover,
            *branch,
            horizontal(parallel.x, 2460, THIRD_ROAD_Y),
        ),
        (
            Switch("XA1", 8, xa_first),
            Switch("XA2", 8, xa_second),
            Switch("T", 7, t_toe),
        ),
        (
            Road("P1", DEPARTURE_Y, 1420, 2450, STANDING_REQUIRED),
            Road("P2", ARRIVAL_Y, parallel.x + 18, 2480, STANDING_REQUIRED),
            Road("P3", THIRD_ROAD_Y, parallel.x + 18, 2460, STANDING_REQUIRED),
            Road("H", DEPARTURE_Y, pocket_clear, pocket_stop, POCKET_REQUIRED),
        ),
        (Stage("C", ARRIVAL_Y, STAGING_LENGTH),),
        (
            Strip("P1 side platform", 1430, 2450, 12, 36),
            Strip("P2 and P3 island platform", parallel.x + 28, 2460, 144, 186),
        ),
    )
