"""Generate and verify the two curved Moor Street passenger variants."""

from __future__ import annotations

import argparse
from math import cos, isclose, sin

from futers_clearances import PlatformEdge, TrackGap
from futers_curve_geometry import Plan, Road, Run, Stage, Strip, Switch, horizontal
from futers_studies import load_templates
from futers_study_drawing import Capacity, MovableStage, Study, study_svg
from futers_worked import Template
from futers_yard import parallel_return
from illustrations import ASSETS, label, panel
from moor_street_worked import (
    DECK_LENGTH,
    DECK_WIDTH,
    END_RESERVE,
    LOCOMOTIVE_ALLOWANCE,
    LOCOMOTIVE_LENGTH,
    MODULE_OVERHANG,
    RAIL_GAP,
    DeckState,
    alignment_panel,
    can_translate,
)

from railway_track_planner.geometry import Point

STOPPING_ALLOWANCE = 20.0
AUTO_LENGTH = 480.0
RAILMOTOR_AND_TRAILER_LENGTH = 560.0
LOCO_TRAIN_LENGTH = 720.0
AUTO_REQUIRED = AUTO_LENGTH + STOPPING_ALLOWANCE
LOCO_TRAIN_REQUIRED = LOCO_TRAIN_LENGTH + STOPPING_ALLOWANCE
ENGINE_REQUIRED = LOCOMOTIVE_LENGTH + LOCOMOTIVE_ALLOWANCE

AUTO_SETTINGS = {"A1": {"T": "main"}, "A2": {"T": "branch"}}
THREE_SETTINGS = {
    "B": {"TB": "branch"},
    "P1": {"TB": "main", "T1": "main"},
    "P2": {"TB": "main", "T1": "branch", "T2": "main"},
    "R": {"TB": "main", "T1": "branch", "T2": "branch"},
}


def auto_study(templates: dict[int, Template]) -> Study:
    """Use one turnout and a shallow curve to feed two fixed-end roads."""
    length, radius = 1450.0, 3700.0
    a1, a2 = 65.0, 145.0
    toe = Point(110, a1)
    second, diverge = parallel_return(templates[7], toe, a2, 820)
    clear, stop, buffers = second.x + 35, length - 50, length - 18
    stage = Stage("C · staging", a1, 520.0)
    plan = Plan(
        "Moor Street · Two auto-train berths",
        "One turnout and fixed buffers for trains driven from either end",
        length,
        190.0,
        radius,
        a2,
        (horizontal(0, buffers, a1), *diverge, horizontal(second.x, buffers, a2)),
        (Switch("T", 7, toe),),
        (Road("A1", a1, clear, stop, AUTO_REQUIRED), Road("A2", a2, clear, stop, AUTO_REQUIRED)),
        (stage,),
        (Strip("Island", clear + 12, stop, a1 + 24, a2 - 24),),
    )
    return Study(
        plan,
        (TrackGap("A1 / A2", 1120, a1, a2),),
        (PlatformEdge("A1 island edge", a1, a1 + 24), PlatformEdge("A2 island edge", a2, a2 - 24)),
        (Capacity("C · coupled-train staging", stage.length, AUTO_REQUIRED),),
        road_labels_above=True,
    )


def deck_coordinate(plan: Plan, first_y: float, along: float, across: float) -> Point:
    """Place a straight deck against the common normal of the fixed mouths."""
    mouth = plan.project(Point(plan.length, first_y))
    angle = plan.length / (2 * plan.scenic_radius)
    return Point(
        mouth.x + along * cos(angle) - across * sin(angle),
        mouth.y + along * sin(angle) + across * cos(angle),
    )


def three_platform_study(templates: dict[int, Template]) -> Study:
    """Keep the main traverser and add a separate outside bay near the entrance."""
    length, radius = 3210.0, 9300.0
    bay_y, p1_y, p2_y, release_y = 58.0, 133.0, 223.0, 283.0
    bay_toe, first_toe, release_toe = Point(150, p1_y), Point(830, p1_y), Point(1680, p2_y)
    # Fit the positive-hand branch once, then reflect it about the common road.
    bay_end, bay_outside = parallel_return(templates[6], bay_toe, 2 * p1_y - bay_y, 820)
    bay_runs = tuple(
        Run(tuple(Point(point.x, 2 * p1_y - point.y) for point in run.points), run.minimum_radius)
        for run in bay_outside
    )
    p2_end, p2_runs = parallel_return(templates[7], first_toe, p2_y, 820)
    release_end, release_runs = parallel_return(templates[8], release_toe, release_y, 820)
    if first_toe.x - bay_end.x < 35 or release_toe.x - p2_end.x < 35:
        raise ValueError("The consecutive turnouts need an intervening plain track join")
    long_clear, long_stop = release_end.x + 35, length - 50
    bay_clear, bay_stop, bay_buffers = 1870.0, 2460.0, 2500.0
    stage = Stage("C · staging", p1_y, 760.0)
    plan = Plan(
        "Moor Street · Three platforms",
        "Short outside bay beside two long platforms and a locomotive release road",
        length,
        328.0,
        radius,
        release_y,
        (
            horizontal(0, length, p1_y),
            *bay_runs,
            horizontal(bay_end.x, bay_buffers, bay_y),
            *p2_runs,
            horizontal(p2_end.x, length, p2_y),
            *release_runs,
            horizontal(release_end.x, length, release_y),
        ),
        (Switch("TB", 6, bay_toe), Switch("T1", 7, first_toe), Switch("T2", 8, release_toe)),
        (
            Road("B · short bay", bay_y, bay_clear, bay_stop, AUTO_REQUIRED),
            Road("P1", p1_y, long_clear, long_stop, LOCO_TRAIN_REQUIRED),
            Road("P2", p2_y, long_clear, long_stop, LOCO_TRAIN_REQUIRED),
            Road("R", release_y, long_clear, long_stop, ENGINE_REQUIRED),
        ),
        (stage,),
        (
            Strip("Bay platform", bay_clear + 12, bay_stop, bay_y - 48, bay_y - 24),
            Strip("Island", long_clear + 12, long_stop, p1_y + 24, p2_y - 24),
        ),
    )
    half_module = DECK_WIDTH / 2 + MODULE_OVERHANG
    throw = release_y - p1_y
    alignment = {
        road: tuple(
            deck_coordinate(plan, p1_y, x, y - p1_y) for x in (RAIL_GAP, RAIL_GAP + DECK_LENGTH)
        )
        for road, y in (("P1", p1_y), ("P2", p2_y), ("R", release_y))
    }
    outlines = tuple(
        deck_coordinate(plan, p1_y, x, y)
        for x, y in (
            (RAIL_GAP, -half_module),
            (RAIL_GAP + DECK_LENGTH + MODULE_OVERHANG, -half_module),
            (RAIL_GAP + DECK_LENGTH + MODULE_OVERHANG, throw + half_module),
            (RAIL_GAP, throw + half_module),
        )
    )
    module = MovableStage(
        "Traverser", outlines, (alignment["P1"],), (alignment["P2"], alignment["R"])
    )
    return Study(
        plan,
        (
            TrackGap("B / P1", 2120, bay_y, p1_y),
            TrackGap("P1 / P2", 2630, p1_y, p2_y),
            TrackGap("P2 / R", 2820, p2_y, release_y),
        ),
        (
            PlatformEdge("Bay platform edge", bay_y, bay_y - 24),
            PlatformEdge("P1 island edge", p1_y, p1_y + 24),
            PlatformEdge("P2 island edge", p2_y, p2_y - 24),
        ),
        (
            Capacity("C · coupled-train staging", stage.length, LOCO_TRAIN_REQUIRED),
            Capacity(
                "C · loco reversal clear of TB",
                stage.length + (bay_toe.x - 30) * plan.scale_at(p1_y),
                ENGINE_REQUIRED,
            ),
            Capacity("Deck between end reserves", DECK_LENGTH - 2 * END_RESERVE, ENGINE_REQUIRED),
        ),
        module,
        road_labels_above=True,
    )


def has_route(
    settings: dict[str, str], nominal: dict[str, str], *, common_clear: bool, berth_clear: bool
) -> bool:
    """Points outside the path may have either setting."""
    return (
        common_clear
        and berth_clear
        and all(settings.get(point) == leg for point, leg in nominal.items())
    )


def turn_back(study: Study, road: Road, length: float, *, driver_at_departure_end: bool) -> bool:
    return driver_at_departure_end and min(
        study.plan.standing_length(road), study.plan.stages[0].length
    ) >= (length + STOPPING_ALLOWANCE)


def verify_studies(auto: Study, three: Study) -> None:
    for study, route_settings in ((auto, AUTO_SETTINGS), (three, THREE_SETTINGS)):
        _, box = study.limits()
        if box.depth >= 600:
            raise ValueError(f"{study.plan.name}: outer footprint must be strictly under 600 mm")
        switch_ids = {point.id for point in study.plan.switches}
        for route, nominal in route_settings.items():
            if not nominal.keys() <= switch_ids:
                raise ValueError(f"Unknown point on {route}")
            for name, trial in route_settings.items():
                if has_route(trial, nominal, common_clear=True, berth_clear=True) != (
                    name == route
                ):
                    raise ValueError(f"Wrong throat setting grants access to {route}")
            if has_route(nominal, nominal, common_clear=False, berth_clear=True):
                raise ValueError(f"An occupied common lead did not block {route}")
            if has_route(nominal, nominal, common_clear=True, berth_clear=False):
                raise ValueError(f"An occupied route did not block {route}")

    layover = next(road for road in three.plan.roads if road.name.startswith("B "))
    for study, road in (*((auto, road) for road in auto.plan.roads), (three, layover)):
        if not turn_back(study, road, AUTO_LENGTH, driver_at_departure_end=True):
            raise ValueError(f"Test auto-train cannot turn back at {road.name}")
        if turn_back(study, road, AUTO_LENGTH, driver_at_departure_end=False):
            raise ValueError(
                f"Train without a leading cab can depart from the fixed end at {road.name}"
            )
        if turn_back(study, road, LOCO_TRAIN_LENGTH, driver_at_departure_end=True):
            raise ValueError(f"A long train exceeds the capacity at {road.name}")
    if turn_back(auto, auto.plan.roads[1], 530.0, driver_at_departure_end=True):
        raise ValueError("A 530 mm unit cannot stand with stopping room on the compact stage")
    if not turn_back(three, layover, RAILMOTOR_AND_TRAILER_LENGTH, driver_at_departure_end=True):
        raise ValueError("The longer railmotor pair cannot use the short bay")

    if three.module is None:
        raise ValueError("The three-platform scheme requires a locomotive traverser")
    plan = three.plan
    angle = plan.length / (2 * plan.scenic_radius)
    for road, rail_path in zip(
        plan.roads[1:], (*three.module.aligned, *three.module.other), strict=True
    ):
        origin = plan.project(Point(plan.length, road.y))
        for point, distance in zip(rail_path, (RAIL_GAP, RAIL_GAP + DECK_LENGTH), strict=True):
            target = Point(origin.x + distance * cos(angle), origin.y + distance * sin(angle))
            if not isclose(point.distance_to(target), 0, abs_tol=1e-8):
                raise ValueError(f"Deck rail missed the exact end gap or tangent at {road.name}")
        locked = DeckState(road.name, mechanically_locked=True)
        for test in ("P1", "P2", "R", "B"):
            if locked.can_cross(test, authorised=True) != (test == road.name):
                raise ValueError(f"The locked deck does not match {road.name}")
    if DeckState("R", mechanically_locked=False).can_cross("R", authorised=True):
        raise ValueError("The release road can open before the deck locks")
    first = (DECK_LENGTH - LOCOMOTIVE_LENGTH) / 2
    if not can_translate(
        first, first + LOCOMOTIVE_LENGTH, stock_secured=True, all_mouths_protected=True
    ):
        raise ValueError("The test locomotive cannot move on the deck")
    if can_translate(-1, 145, stock_secured=True, all_mouths_protected=True):
        raise ValueError("An overhanging load can move toward the release road")


def auto_panel(top: int) -> tuple[str, int]:
    return (
        "".join(
            (
                panel(36, top, 614, 126),
                label(58, top + 38, "Turn back with the train coupled", "heading"),
                label(58, top + 67, "Bring 480 mm of stock into either berth.", "note"),
                label(58, top + 93, "Change driving ends. Reserve C before departing.", "note"),
                panel(670, top, 614, 126),
                label(692, top + 38, "Both platforms share the throat", "heading"),
                label(
                    692, top + 67, "A train may wait in one berth while the other arrives.", "note"
                ),
                label(692, top + 93, "An occupied C prevents either train from departing.", "note"),
            )
        ),
        126,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify both checked-in SVGs")
    args = parser.parse_args()
    templates = load_templates()
    auto, three = auto_study(templates), three_platform_study(templates)
    verify_studies(auto, three)
    for filename, content in (
        ("moor-street-auto-train.svg", study_svg(auto, additional_panel=auto_panel)),
        ("moor-street-three-platform.svg", study_svg(three, additional_panel=alignment_panel)),
    ):
        path = ASSETS / filename
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                parser.exit(1, f"Stale asset {path.name}. Regenerate with {__file__}.\n")
        else:
            path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
