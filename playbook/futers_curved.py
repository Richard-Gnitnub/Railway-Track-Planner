"""Victoria Park plan and entry point for the dimensioned Futers studies."""

from __future__ import annotations

from futers_curve_geometry import (
    Plan,
    Road,
    Stage,
    Strip,
    Switch,
    horizontal,
)
from futers_worked import Template
from futers_yard import parallel_return, regular_crossover

from railway_track_planner.geometry import Point

VICTORIA_PILOT_REQUIRED = 110.0
VICTORIA_PILOT_CLEAR_TOE_SETBACK = 20.0


def victoria_reversal_length(plan: Plan) -> float:
    """Clear room for the pilot on the common leg between T3 and standing stock."""
    p3 = next(road for road in plan.roads if road.name == "P3")
    start = plan.switches[2].at.x + VICTORIA_PILOT_CLEAR_TOE_SETBACK
    return (p3.start - start) * plan.scale_at(p3.y)


def victoria_park(templates: dict[int, Template]) -> Plan:
    """Single staging road, two passenger faces, parcels and a pilot pocket."""
    b6, b8 = templates[6], templates[8]
    y_parcels, y_short, y_long = 60.0, 145.0, 195.0
    first = Point(95.0, y_parcels)
    short_toe = Point(510.0, y_parcels)
    long_toe, crossover = regular_crossover(b6, first, y_long)
    parallel, short_branch = parallel_return(b8, short_toe, y_short, 680.0)
    stop_long, stop_short, stop_parcels, stop_pocket = 1910.0, 1730.0, 1760.0, 480.0
    clear_long, clear_short, clear_pocket = long_toe.x + 145.0, parallel.x, 600.0

    plan = Plan(
        "Victoria Park",
        "Single approach, two passenger faces, parcels and a pilot pocket",
        1970.0,
        280.0,
        2850.0,
        y_long,
        (
            horizontal(0, stop_parcels, y_parcels),
            *crossover,
            horizontal(stop_pocket, stop_long, y_long),
            *short_branch,
            horizontal(parallel.x, stop_short, y_short),
        ),
        (Switch("T1", 6, first), Switch("T2", 8, short_toe), Switch("T3", 6, long_toe)),
        (
            Road("Parcels", y_parcels, clear_short, stop_parcels, 220),
            Road("P2", y_short, clear_short, stop_short, 340),
            Road("P3", y_long, clear_long, stop_long, 500),
            Road("H", y_long, clear_pocket, stop_pocket, VICTORIA_PILOT_REQUIRED),
        ),
        (Stage("C", y_parcels, 520),),
        (
            Strip("Parcels platform", clear_short + 10, stop_parcels, 16, 36),
            Strip("P2 platform", clear_short + 10, stop_short, 84, 121),
            Strip("P3 platform", clear_long + 10, stop_long, 219, 257),
        ),
    )
    if victoria_reversal_length(plan) < VICTORIA_PILOT_REQUIRED:
        raise ValueError("Victoria Park cannot reverse its pilot clear of T3 and the P3 train")
    return plan


def main() -> None:
    from futers_studies import main as run_studies

    run_studies()


if __name__ == "__main__":
    main()
