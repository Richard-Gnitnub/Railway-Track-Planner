"""Regenerate or check the eight dimensioned Futers plans."""

from __future__ import annotations

import argparse
import json

import futers_gallowgate as gate
from futers_branch_termini import (
    ashleigh,
    glen_bogle,
    glen_traverser_envelope,
    glen_traverser_positions,
)
from futers_clearances import PlatformEdge, TrackGap
from futers_curved import victoria_park, victoria_reversal_length
from futers_haymarket import haymarket, haymarket_reversal_length
from futers_study_drawing import Capacity, MovableStage, Study, study_svg
from futers_variants import double_track, tram_terminal
from futers_worked import Template
from futers_yard import fisherrow, fisherrow_reversal_length
from illustrations import ASSETS, document, group

from railway_track_planner.geometry import Point


def gallowgate(templates: dict[int, Template]) -> Study:
    plan = gate.station_plan(templates)
    release = gate.release_geometry()
    outline, _, _ = gate.geometry_extent(plan, release)
    mouth = plan.project(Point(plan.length, (gate.PLATFORM_Y + gate.BYPASS_Y) / 2))
    heading = plan.length / (2 * plan.scenic_radius)
    platform, bypass, _ = release

    def at(points: tuple[Point, ...]) -> tuple[Point, ...]:
        return tuple(gate.local_point(mouth, heading, point) for point in points)

    approaches = tuple(
        at(road.approach.sample() + (road.tangent.end.point,)) for road in (platform, bypass)
    )
    module = MovableStage(
        "Sector plate",
        outline,
        approaches + (at((platform.deck.start.point, platform.deck.end.point)),),
        (at((bypass.deck.start.point, bypass.deck.end.point)),),
    )
    clearance = plan.stages[0].length + (plan.switches[0].at.x - 20) * plan.scale_at(
        gate.PLATFORM_Y
    )
    return Study(
        plan,
        (
            TrackGap("Platform / bypass", 2250, gate.PLATFORM_Y, gate.BYPASS_Y),
            TrackGap("Bypass / parcels", 2310, gate.BYPASS_Y, gate.PARCELS_Y),
            TrackGap("Parcels / shunter pocket", 2230, gate.PARCELS_Y, gate.POCKET_Y),
        ),
        (PlatformEdge("Passenger platform edge", gate.PLATFORM_Y, 34),),
        (
            Capacity("C · release reversal", clearance, gate.RELEASE_REQUIRED),
            Capacity(
                "Sector plate between end stops",
                gate.PLATE_LENGTH - 2 * gate.END_SETBACK,
                gate.RELEASE_REQUIRED,
            ),
        ),
        module,
        24,
    )


def sector_plate_svg() -> str:
    return document(
        1296,
        328,
        "Gallowgate sector plate",
        "Two aligned positions and the light-engine move",
        group(0, -246, gate.draw_release(gate.release_geometry())),
        description="Sector plate in platform and bypass alignment, with the three release steps.",
    )


def studies(templates: dict[int, Template]) -> tuple[tuple[str, Study], ...]:
    victoria = victoria_park(templates)
    newcastle = haymarket(templates)
    fish = fisherrow(templates)
    glen = glen_bogle(templates)
    traverser = glen_traverser_positions(glen)
    alternate = tuple(
        dict.fromkeys(
            track for position in traverser for track in position if track not in traverser[1]
        )
    )
    return (
        (
            "futers-victoria-park.svg",
            Study(
                victoria,
                (TrackGap("Parcels / P2", 1500, 60, 145), TrackGap("P2 / P3", 1550, 145, 195)),
                (
                    PlatformEdge("Parcels loading edge", 60, 36),
                    PlatformEdge("Parcels / back of P2 platform", 60, 84),
                    PlatformEdge("P2 platform edge", 145, 121),
                    PlatformEdge("P3 platform edge", 195, 219),
                ),
                (Capacity("Pilot reversal past T3", victoria_reversal_length(victoria), 110),),
            ),
        ),
        (
            "futers-newcastle-haymarket.svg",
            Study(
                newcastle,
                (TrackGap("P1 / P2 across the island", 1470, 95, 225),),
                (PlatformEdge("P1 island edge", 225, 201), PlatformEdge("P2 island edge", 95, 119)),
                (
                    Capacity(
                        "C2 · platform-transfer reversal", haymarket_reversal_length(newcastle), 500
                    ),
                ),
            ),
        ),
        (
            "futers-fisherrow.svg",
            Study(
                fish,
                (
                    TrackGap("Goods 1 / goods 2", 1485, 60, 110),
                    TrackGap("Goods 2 / exchange road", 1530, 110, 160),
                ),
                moves=(
                    Capacity("C · coupled cut clear of T1", fisherrow_reversal_length(fish), 370),
                ),
            ),
        ),
        (
            "futers-ashleigh.svg",
            Study(
                ashleigh(templates),
                (
                    TrackGap("Platform / goods siding", 985, 125, 200),
                    TrackGap("Bypass / platform", 1930, 65, 125),
                ),
                (
                    PlatformEdge("Passenger platform edge", 125, 150),
                    PlatformEdge("Goods / back of platform", 200, 176),
                    PlatformEdge("Cattle dock edge", 65, 40),
                ),
            ),
        ),
        (
            "futers-glen-bogle.svg",
            Study(
                glen,
                (
                    TrackGap("Bypass / platform", 1530, 130, 205),
                    TrackGap("Goods 1 / bypass", 1670, 75, 130),
                    TrackGap("Goods 2 / goods 1", 2250, 20, 75),
                ),
                (
                    PlatformEdge("Passenger platform edge", 205, 229),
                    PlatformEdge("Goods platform edge", 75, 101),
                ),
                (Capacity("Aligned traverser road", 500, 310),),
                MovableStage(
                    "Traverser sweep", glen_traverser_envelope(glen), traverser[1], alternate
                ),
            ),
        ),
        ("futers-gallowgate.svg", gallowgate(templates)),
        (
            "futers-victoria-park-double.svg",
            Study(
                double_track(templates),
                (
                    TrackGap("C1 / C2, approach", 100, 74, 124),
                    TrackGap("Parcels / P2", 1700, 74, 136),
                    TrackGap("P2 / P3, at the platform", 1740, 136, 212),
                ),
                (
                    PlatformEdge("Parcels loading edge", 74, 51),
                    PlatformEdge("P2 platform edge", 136, 159),
                    PlatformEdge("P3 / back of P2 platform", 212, 189),
                    PlatformEdge("P3 platform edge", 212, 235),
                ),
            ),
        ),
        (
            "futers-haymarket-tram.svg",
            Study(
                tram_terminal(templates),
                (
                    TrackGap("Lower / centre approach", 90, 75, 135),
                    TrackGap("Centre / upper approach", 90, 135, 195),
                    TrackGap("P1 / P2 at the terminus", 1150, 75, 195),
                ),
                (
                    PlatformEdge("P1 tram stop edge", 195, 218),
                    PlatformEdge("P2 tram stop edge", 75, 52),
                ),
            ),
        ),
    )


def load_templates() -> dict[int, Template]:
    data = json.loads((ASSETS / "futers-b-turnouts.json").read_text(encoding="utf-8"))
    return {
        row["number"]: Template(
            row["number"],
            row["minimum_radius_mm"],
            tuple(Point(*point) for point in row["branch_xy_mm"]),
        )
        for row in data["turnouts"]
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed SVGs")
    args = parser.parse_args()
    templates = load_templates()
    all_studies = studies(templates)
    figures = {name: study_svg(study) for name, study in all_studies}
    figures["futers-gallowgate-release.svg"] = sector_plate_svg()
    for name, figure in figures.items():
        path = ASSETS / name
        if args.check:
            if not path.is_file() or figure != path.read_text(encoding="utf-8"):
                raise SystemExit(f"Regenerate {path.name} with playbook/futers_studies.py")
        else:
            path.write_text(figure, encoding="utf-8")
    for _, study in all_studies:
        _, extent = study.limits()
        plan = study.plan
        gaps = ", ".join(
            f"{gap.centre_spacing(plan):g} mm centres / {gap.body_gap(plan):.1f} mm clear"
            for gap in study.gaps
        )
        print(
            f"{plan.name}: {extent.depth:.1f} mm deep, R{plan.minimum_radius_bound():.1f}, {gaps}"
        )


if __name__ == "__main__":
    main()
