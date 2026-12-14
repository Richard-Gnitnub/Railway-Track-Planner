"""A dimensioned Minories variation with a two-road parcels kick-back."""

from dataclasses import replace

from futers_curve_geometry import Plan, Road, Run, Strip, Switch, horizontal
from futers_worked import Template
from futers_yard import parallel_return
from minories_geometry import DEPARTURE_Y, minories

from railway_track_planner.geometry import Point

PARCELS_REQUIRED = 370.0
HANDOVER_REQUIRED = 460.0
RETURN_RADIUS = 720.0


def _return_below(
    template: Template, toe: Point, target_y: float, direction: int
) -> tuple[float, tuple[Run, ...]]:
    """Reflect a standard return to the outer side of the approach."""
    end, runs = parallel_return(template, Point(0, 0), toe.y - target_y, RETURN_RADIUS)
    return toe.x + direction * end.x, tuple(
        Run(
            tuple(Point(toe.x + direction * point.x, toe.y - point.y) for point in run.points),
            run.minimum_radius,
        )
        for run in runs
    )


def parcels(templates: dict[int, Template]) -> Plan:
    """Retain the passenger throat and add two roads reached by a reversal on H."""
    base = minories(templates)
    offset = 160.0
    headshunt_y, parcels1_y, parcels2_y = 146.0, 95.0, 25.0
    entrance = Point(1740, DEPARTURE_Y + offset)
    kickback = Point(2465, headshunt_y)
    fan = Point(1925, parcels1_y)

    lead_join, entrance_runs = _return_below(templates[6], entrance, headshunt_y, 1)
    q1_join, kickback_runs = _return_below(templates[6], kickback, parcels1_y, -1)
    q2_join, fan_runs = _return_below(templates[7], fan, parcels2_y, -1)

    arrival_exit = next(switch.at.x for switch in base.switches if switch.id == "XA2")
    if min(entrance.x - arrival_exit, kickback.x - lead_join, q1_join - fan.x) < 40:
        raise ValueError("Minories parcels throat leaves too little plain track between toes")

    headshunt_limit, headshunt_stop = kickback.x + 45, 2970.0
    q1_stop, q2_stop = 820.0, 835.0
    parcels_limit = q2_join - 20

    def raised(point: Point) -> Point:
        return Point(point.x, point.y + offset)

    return replace(
        base,
        name="Minories with a parcels kick-back",
        subtitle="Two directional approaches, three platforms and two reversing parcels roads",
        depth=base.depth + offset,
        scenic_radius=10_000.0,
        datum_y=base.datum_y + offset,
        runs=(
            *(
                replace(run, points=tuple(raised(point) for point in run.points))
                for run in base.runs
            ),
            *entrance_runs,
            horizontal(lead_join, headshunt_stop, headshunt_y),
            *kickback_runs,
            horizontal(q1_stop, q1_join, parcels1_y),
            *fan_runs,
            horizontal(q2_stop, q2_join, parcels2_y),
        ),
        switches=(
            *(replace(switch, at=raised(switch.at)) for switch in base.switches),
            Switch("EP", 6, entrance),
            Switch("KP", 6, kickback),
            Switch("TP", 7, fan),
        ),
        roads=(
            *(
                replace(road, y=road.y + offset, start=2360 if road.name == "P1" else road.start)
                for road in base.roads
            ),
            Road("H", headshunt_y, headshunt_limit, headshunt_stop, HANDOVER_REQUIRED),
            Road("Q1", parcels1_y, parcels_limit, q1_stop, PARCELS_REQUIRED),
            Road("Q2", parcels2_y, parcels_limit, q2_stop, PARCELS_REQUIRED),
        ),
        stages=tuple(replace(stage, y=stage.y + offset) for stage in base.stages),
        strips=(
            *(
                replace(
                    strip,
                    x0=2380 if strip.name == "P1 side platform" else strip.x0 + 30,
                    y0=strip.y0 + offset,
                    y1=strip.y1 + offset,
                )
                for strip in base.strips
            ),
            Strip("Parcels dock", 870, parcels_limit - 70, 49, 71),
        ),
    )
