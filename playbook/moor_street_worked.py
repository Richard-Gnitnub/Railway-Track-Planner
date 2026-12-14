"""Generate and check the Moor Street locomotive-release planning study."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from math import cos, isclose, sin

from futers_clearances import PlatformEdge, TrackGap
from futers_curve_geometry import Plan, Road, Stage, Strip, Switch, horizontal
from futers_studies import load_templates
from futers_study_drawing import Capacity, MovableStage, Study, study_svg
from futers_yard import parallel_return
from illustrations import ASSETS, COPPER, INK, TEAL, arrow, label, panel, rail

from railway_track_planner.geometry import Point

LANDINGS = {"P1": 65.0, "P2": 155.0, "R": 215.0}
SCENE_LENGTH = 2700.0
SCENE_RADIUS = 6600.0
STAGING_LENGTH = 760.0
TRAIN_REQUIRED = 720.0 + 20.0
LOCOMOTIVE_LENGTH = 90.0
LOCOMOTIVE_ALLOWANCE = 20.0
DECK_LENGTH = 150.0
DECK_WIDTH = 44.0
RAIL_GAP = 1.0
END_RESERVE = 8.0
MODULE_OVERHANG = 14.0
SITE_STOP_BACK = 50.0
TOE_CLEARANCE = 30.0
ASSET = ASSETS / "moor-street-worked.svg"

THROAT_SETTINGS = {
    "P1": {"T1": "main"},
    "P2": {"T1": "branch", "T2": "main"},
    "R": {"T1": "branch", "T2": "branch"},
}


@dataclass(frozen=True)
class DeckState:
    """Operating conditions on the one moving road."""

    landing: str | None
    mechanically_locked: bool

    def can_cross(self, road: str, *, authorised: bool) -> bool:
        return authorised and self.mechanically_locked and self.landing == road


def can_translate(
    first_end: float,
    last_end: float,
    *,
    stock_secured: bool,
    all_mouths_protected: bool,
) -> bool:
    """Model the planned guard for a loaded movement, including both end reserves."""
    return (
        stock_secured
        and all_mouths_protected
        and END_RESERVE <= first_end < last_end <= DECK_LENGTH - END_RESERVE
    )


def can_return(
    locked_turnouts: dict[str, str],
    *,
    release_road_clear: bool,
    common_clear: bool,
    pocket_mm: float,
) -> bool:
    return (
        release_road_clear
        and common_clear
        and locked_turnouts == THROAT_SETTINGS["R"]
        and pocket_mm >= LOCOMOTIVE_LENGTH + LOCOMOTIVE_ALLOWANCE
    )


def deck_frame(plan: Plan, x: float, y: float) -> Point:
    """Use the terminating track tangent and its normal at the platform mouths."""
    origin = plan.project(Point(plan.length, LANDINGS["P1"]))
    heading = plan.length / (2 * plan.scenic_radius)
    return Point(
        origin.x + x * cos(heading) - y * sin(heading),
        origin.y + x * sin(heading) + y * cos(heading),
    )


def deck_road(plan: Plan, road: str) -> tuple[Point, Point]:
    lateral = LANDINGS[road] - LANDINGS["P1"]
    return (
        deck_frame(plan, RAIL_GAP, lateral),
        deck_frame(plan, RAIL_GAP + DECK_LENGTH, lateral),
    )


def make_study() -> Study:
    p1, p2, release = LANDINGS.values()
    templates = load_templates()
    toe_1, toe_2 = Point(200, p1), Point(1075, p2)
    into_p2, first_branch = parallel_return(templates[7], toe_1, p2, 820)
    into_release, second_branch = parallel_return(templates[8], toe_2, release, 820)
    if toe_2.x - into_p2.x < 35:
        raise ValueError("T2 must follow the P2 return with a plain-track join")
    clear = into_release.x + 35
    stop = SCENE_LENGTH - SITE_STOP_BACK
    plan = Plan(
        "Birmingham Moor Street",
        "Two platforms and one locomotive-release road",
        SCENE_LENGTH,
        255.0,
        SCENE_RADIUS,
        release,
        (
            horizontal(0, SCENE_LENGTH, p1),
            *first_branch,
            horizontal(into_p2.x, SCENE_LENGTH, p2),
            *second_branch,
            horizontal(into_release.x, SCENE_LENGTH, release),
        ),
        (Switch("T1", 7, toe_1), Switch("T2", 8, toe_2)),
        (
            Road("P1", p1, clear, stop, TRAIN_REQUIRED),
            Road("P2", p2, clear, stop, TRAIN_REQUIRED),
            Road("R", release, clear, stop, LOCOMOTIVE_LENGTH + LOCOMOTIVE_ALLOWANCE),
        ),
        (Stage("C · staging", p1, STAGING_LENGTH),),
        (Strip("Island platform", clear + 12, stop, p1 + 24, p2 - 24),),
    )
    pocket = STAGING_LENGTH + (toe_1.x - TOE_CLEARANCE) * plan.scale_at(p1)
    half_module = DECK_WIDTH / 2 + MODULE_OVERHANG
    throw = release - p1
    outline = tuple(
        deck_frame(plan, x, y)
        for x, y in (
            (RAIL_GAP, -half_module),
            (RAIL_GAP + DECK_LENGTH + MODULE_OVERHANG, -half_module),
            (RAIL_GAP + DECK_LENGTH + MODULE_OVERHANG, throw + half_module),
            (RAIL_GAP, throw + half_module),
        )
    )
    module = MovableStage(
        "Traverser",
        outline,
        (deck_road(plan, "P1"),),
        (deck_road(plan, "P2"), deck_road(plan, "R")),
    )
    return Study(
        plan,
        (TrackGap("P1 / P2", 2160, p1, p2), TrackGap("P2 / R", 2330, p2, release)),
        (PlatformEdge("P1 island edge", p1, p1 + 24), PlatformEdge("P2 island edge", p2, p2 - 24)),
        (
            Capacity("Common lead · reversal", pocket, LOCOMOTIVE_LENGTH + LOCOMOTIVE_ALLOWANCE),
            Capacity("C · coupled-train staging", STAGING_LENGTH, TRAIN_REQUIRED),
            Capacity(
                "Deck between end reserves",
                DECK_LENGTH - 2 * END_RESERVE,
                LOCOMOTIVE_LENGTH + LOCOMOTIVE_ALLOWANCE,
            ),
        ),
        module,
        road_labels_above=True,
    )


def verify_release(study: Study) -> None:
    plan = study.plan
    for road, lateral in LANDINGS.items():
        mouth = plan.project(Point(plan.length, lateral))
        front, back = deck_road(plan, road)
        heading = plan.length / (2 * plan.scenic_radius)
        for point, length in ((front, RAIL_GAP), (back, RAIL_GAP + DECK_LENGTH)):
            target = Point(mouth.x + length * cos(heading), mouth.y + length * sin(heading))
            if point.distance_to(target) > 1e-8:
                raise ValueError(f"Traverser does not share the mouth tangent at {road}")
        locked = DeckState(road, mechanically_locked=True)
        if any(locked.can_cross(other, authorised=True) != (other == road) for other in LANDINGS):
            raise ValueError(f"Wrong road can cross the aligned traverser at {road}")
        if locked.can_cross(road, authorised=False):
            raise ValueError("A protected approach appears open")
    if DeckState("R", mechanically_locked=False).can_cross("R", authorised=True):
        raise ValueError("An unlocked deck accepts a rail movement")
    if any(DeckState(None, False).can_cross(road, authorised=True) for road in LANDINGS):
        raise ValueError("A movement is possible during deck travel")

    first = (DECK_LENGTH - LOCOMOTIVE_LENGTH) / 2
    last = first + LOCOMOTIVE_LENGTH
    if not can_translate(first, last, stock_secured=True, all_mouths_protected=True):
        raise ValueError("The test locomotive cannot make the intended transfer")
    if can_translate(-2, 153, stock_secured=True, all_mouths_protected=True):
        raise ValueError("An overhanging load can move")
    if can_translate(first, last, stock_secured=True, all_mouths_protected=False):
        raise ValueError("A load can move with an unprotected mouth")
    if can_translate(first, last, stock_secured=False, all_mouths_protected=True):
        raise ValueError("An unsecured load can move")

    pocket = study.moves[0].usable
    for locked, road_clear, common_clear, usable, expected in (
        (THROAT_SETTINGS["R"], True, True, pocket, True),
        (THROAT_SETTINGS["R"], False, True, pocket, False),
        (THROAT_SETTINGS["R"], True, False, pocket, False),
        (THROAT_SETTINGS["P2"], True, True, pocket, False),
        (THROAT_SETTINGS["R"], True, True, 100, False),
    ):
        permitted = can_return(
            locked,
            release_road_clear=road_clear,
            common_clear=common_clear,
            pocket_mm=usable,
        )
        if permitted != expected:
            raise ValueError("Release-road occupancy or reversal interlocking failed")
    if not isclose(LANDINGS["R"] - LANDINGS["P1"], 150):
        raise ValueError("Deck throw changed")


def alignment_panel(top: int) -> tuple[str, int]:
    parts = []
    for left, road, heading, note in (
        (36, "P1", "1 · Release from P1", "Lock the deck and draw the engine fully on."),
        (670, "R", "2 · Return on R", "Translate 150 mm, lock at R, then reverse."),
    ):
        x_mouth, y_first = left + 194, top + 112
        scale = 1.12
        positions = {
            name: round(y_first + scale * (y - LANDINGS["P1"])) for name, y in LANDINGS.items()
        }
        aligned_y = positions[road]
        deck_right = x_mouth + scale * DECK_LENGTH
        halfwidth = scale * DECK_WIDTH / 2
        parts.extend(
            (
                panel(left, top, 614, 360),
                label(left + 22, top + 39, heading, "heading"),
                label(left + 22, top + 64, note, "note"),
                f'<rect x="{x_mouth}" y="{y_first - 39}" width="184" height="247" '
                'fill="#eae5da" stroke="#b3a18d" stroke-dasharray="5 4"/>',
                f'<rect x="{x_mouth}" y="{aligned_y - halfwidth:.1f}" width="168" '
                f'height="{2 * halfwidth:.1f}" rx="3" fill="#cce1d4" stroke="{TEAL}"/>',
            )
        )
        for name, yy in positions.items():
            active = name == road
            parts.extend(
                (
                    label(left + 22, yy + 5, name, "label"),
                    rail(f"M {left + 61} {yy} H {x_mouth - 3}", TEAL if active else INK, 2.1),
                )
            )
            if not active:
                parts.append(rail(f"M {x_mouth - 7} {yy - 7} v 14", COPPER, 2.6))
        loco_first = x_mouth + scale * (DECK_LENGTH - LOCOMOTIVE_LENGTH) / 2
        parts.extend(
            (
                rail(f"M {x_mouth} {aligned_y} H {deck_right:.1f}", TEAL, 2.3),
                f'<rect x="{loco_first:.1f}" y="{aligned_y - 8}" width="{LOCOMOTIVE_LENGTH * scale:.1f}"'
                f' height="16" rx="4" fill="{TEAL}"/>',
                rail(f"M {deck_right:.1f} {aligned_y - 6} v 12", INK, 2),
                arrow(f"M {x_mouth + 220} {y_first} V {positions['R']}"),
                label(x_mouth + 236, top + 197, "150 mm throw", "small"),
                label(x_mouth + 236, positions["P2"] + 5, "P2 stop", "small"),
                rail(f"M {x_mouth + 215} {positions['P2']} h 10", TEAL, 1.5),
                label(left + 22, top + 338, "Copper stops protect unselected mouths.", "small"),
            )
        )
    return "".join(parts), 360


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="require the tracked SVG to match")
    args = parser.parse_args()
    study = make_study()
    verify_release(study)
    drawing = study_svg(study, additional_panel=alignment_panel)
    if args.check:
        if ASSET.read_text(encoding="utf-8") != drawing:
            parser.exit(1, f"Stale asset: {ASSET.name}\n")
    else:
        ASSET.write_text(drawing, encoding="utf-8")


if __name__ == "__main__":
    main()
