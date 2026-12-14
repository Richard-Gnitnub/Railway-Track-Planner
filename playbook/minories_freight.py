"""Extend the established Minories throat to a freight continuation beyond P1."""

from dataclasses import replace

from futers_curve_geometry import Plan, Stage, horizontal
from futers_worked import Template
from minories_geometry import DEPARTURE_Y, minories

FREIGHT_STAGE_LENGTH = 660.0
FREIGHT_STAGE_REQUIRED = 600.0


def freight_through(templates: dict[int, Template]) -> Plan:
    base = minories(templates)
    # P1 keeps the same passenger standing marks. Its track now continues
    # to a tangent staging road at the east end of the scenic arc.
    before = horizontal(0, base.roads[0].stop, DEPARTURE_Y)
    if base.runs.count(before) != 1:
        raise ValueError("Cannot identify the existing P1 road to extend")
    extended = horizontal(0, base.length, DEPARTURE_Y)
    return replace(
        base,
        name="Minories with a freight continuation",
        subtitle="P1 takes through freight to an eastern staging road",
        runs=tuple(extended if run == before else run for run in base.runs),
        stages=(*base.stages, Stage("E", DEPARTURE_Y, FREIGHT_STAGE_LENGTH, at_exit=True)),
    )
