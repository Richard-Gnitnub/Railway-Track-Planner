"""Generate the independent train elevator study over accepted Maryport R13."""

import argparse
import json
from collections.abc import Sequence
from itertools import batched, pairwise
from pathlib import Path
from typing import NamedTuple

from maryport_se_helix import (
    FEATURES_TO_DRAW,
    R13_SHA256,
    STAGE_ALLOWANCE,
    STOCK_HALF,
    TRAIN,
    XY,
    Reference,
    accepted_reference,
    compact,
)
from maryport_se_helix_access import fascia_crossings, rectangle
from maryport_se_helix_supports import edges, inside, separation, shapes_overlap, square

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "maryport_train_elevator_viewer.html"
ASSETS = HERE / "assets"

CENTRAL_X = 1450
WEST_X = 650
LIFT_SOUTH = 240
LIFT_NORTH = 1520
STAGE_SOUTH = 1521
STAGE_NORTH = 2801
DECK_WIDTH = 120
GUIDE_WIDTH = 200
POST_WIDTH = 30
POST_OFFSET = (GUIDE_WIDTH - POST_WIDTH) / 2
END_RESERVE = 15
AISLE_SECTION = 900
LEVELS = {"upper_mm": -130, "lower_mm": -415, "travel_mm": 285}
DEFAULTS = {
    "board_mm": 40,
    "stock_mm": 70,
    "reserve_mm": 5,
    "stack_mm": 12,
    "train_mm": TRAIN,
    "stop_mm": STAGE_ALLOWANCE,
}


class Box(NamedTuple):
    west: float
    east: float
    south: float
    north: float

    @property
    def polygon(self) -> list[XY]:
        return rectangle(*self)


def footprint(x: float, width: float, south: float, north: float) -> Box:
    return Box(x - width / 2, x + width / 2, south, north)


def shelf_span(box: Box, shelves: Sequence[list[XY]]) -> tuple[float, float] | None:
    """Return the bounding north–south span of the footprint covered by R13 boards."""
    overlaps = []
    for shelf in shelves:
        # The fixed-board outline folds back on itself to encode the aisle
        # hole. Measure interior intervals by parity to preserve that hole.
        outline = list(edges(shelf))
        breaks = {box.south, box.north}
        breaks.update(
            y for x, y in shelf if box.west <= x <= box.east and box.south < y < box.north
        )
        for a, b in outline:
            for x in (box.west, box.east):
                if min(a[0], b[0]) < x < max(a[0], b[0]):
                    y = a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
                    if box.south < y < box.north:
                        breaks.add(y)
        for start, end in pairwise(sorted(breaks)):
            y = (start + end) / 2
            hits = sorted(
                a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
                for a, b in outline
                if (a[1] > y) != (b[1] > y)
            )
            if any(max(west, box.west) < min(east, box.east) for west, east in batched(hits, 2)):
                overlaps.extend((start, end))
    if overlaps:
        return round(min(overlaps), 3), round(max(overlaps), 3)
    return None


def door_gap(polygon: list[XY], door: list[XY]) -> float:
    if shapes_overlap(polygon, door):
        return 0
    outline = door if door[-1] == door[0] else [*door, door[0]]
    return round(separation(polygon, outline), 3)


def screen_tracks(polygon: list[XY], reference: Reference) -> list[dict]:
    """List trial stock corridors whose 27 mm half-width projects onto a footprint."""
    contacts = []
    for name, track in reference.tracks.items():
        centre_gap = separation(polygon, track)
        if centre_gap < STOCK_HALF:
            contacts.append({"id": name, "centre_gap_mm": round(centre_gap, 3)})
    return contacts


def fascia_gaps(box: Box, fascia: list[XY], sections: Sequence[float]) -> tuple[float, float]:
    """Measure smallest horizontal gaps to each fascia across the given sections."""
    crossings = [fascia_crossings(fascia, y) for y in sections]
    return (
        round(min(box.west - west for west, _ in crossings), 3),
        round(min(east - box.east for _, east in crossings), 3),
    )


def road_dimensions(x: float, box: Box) -> dict:
    length = box.north - box.south
    return {
        "x_mm": x,
        "south_mm": box.south,
        "north_mm": box.north,
        "length_mm": length,
        "width_mm": box.east - box.west,
        "reserve_mm": END_RESERVE,
        "usable_mm": length - 2 * END_RESERVE,
        "polygon": box.polygon,
    }


def placement(reference: Reference, x: float) -> dict:
    deck = footprint(x, DECK_WIDTH, LIFT_SOUTH, LIFT_NORTH)
    stage = footprint(x, DECK_WIDTH, STAGE_SOUTH, STAGE_NORTH)
    guide = footprint(x, GUIDE_WIDTH, LIFT_SOUTH, LIFT_NORTH)
    room = reference.features["ROOM"]
    shelves = [reference.features[key] for key in ("FIXED-BOARD", "NE-LIFT-OUT")]
    door = reference.features["NE-DOOR-SWING"]
    fascia = reference.features["FASCIA"]
    if not all(inside(point, room) for point in (*guide.polygon, *stage.polygon)):
        raise ValueError("Trial elevator or staging extends outside the accepted room")

    posts = []
    for end, y in (("south", 650), ("north", 1480)):
        for side, post_x in (("west", x - POST_OFFSET), ("east", x + POST_OFFSET)):
            polygon = square((post_x, y), POST_WIDTH)
            posts.append(
                {
                    "id": f"{end}-{side}",
                    "center": (post_x, y),
                    "polygon": polygon,
                    "under_shelf": any(shapes_overlap(polygon, shelf) for shelf in shelves),
                    "door_clearance_mm": door_gap(polygon, door),
                    "deck_gap_mm": round(separation(polygon, [*deck.polygon, deck.polygon[0]]), 3),
                    "r13_stock_projections": screen_tracks(polygon, reference),
                }
            )

    guide_west, guide_east = fascia_gaps(guide, fascia, [AISLE_SECTION])
    # The source fascia is piecewise linear. Extrema in the staging band
    # occur at one of the band ends or at a vertex of the accepted fascia.
    stage_sections = sorted(
        {stage.south, stage.north, *(y for _, y in fascia if stage.south < y < stage.north)}
    )
    stage_west, stage_east = fascia_gaps(stage, fascia, stage_sections)
    north = shelf_span(Box(stage.west, stage.east, stage.north, max(y for _, y in room)), shelves)
    shelf = {
        name: shelf_span(box, shelves)
        for name, box in (("deck", deck), ("guide", guide), ("stage", stage))
    }
    overlaps = {
        f"{name}_over_shelf_length_mm": round(span[1] - span[0], 3) if span is not None else 0
        for name, span in shelf.items()
    }
    stage_gap = door_gap(stage.polygon, door)
    guide_gap = door_gap(guide.polygon, door)
    return {
        "deck": road_dimensions(x, deck),
        "stage": {
            **road_dimensions(x, stage),
            "gap_mm": stage.south - deck.north,
            "reach_mm": DECK_WIDTH / 2,
            "door_clearance_mm": stage_gap,
        },
        "guide": {
            "polygon": guide.polygon,
            "width_mm": GUIDE_WIDTH,
            "length_mm": guide.north - guide.south,
            "door_clearance_mm": guide_gap,
            "posts": posts,
        },
        "clearance": {
            **overlaps,
            "shelf_spans_mm": shelf,
            "door_gap_mm": min(stage_gap, guide_gap),
            "aisle_y_mm": AISLE_SECTION,
            "guide_west_gap_mm": guide_west,
            "guide_east_gap_mm": guide_east,
            "stage_west_gap_mm": stage_west,
            "stage_east_gap_mm": stage_east,
            "stage_north_gap_mm": round(north[0] - stage.north, 3) if north else None,
        },
        "plan_tracks": {
            name: screen_tracks(box.polygon, reference)
            for name, box in (("deck", deck), ("guide", guide), ("stage", stage))
        },
    }


def vertical_clearance(board_mm: float) -> dict:
    stock_with_reserve = DEFAULTS["stock_mm"] + DEFAULTS["reserve_mm"]
    upper_opening = -LEVELS["upper_mm"] - board_mm
    lower_opening = -LEVELS["lower_mm"] - board_mm
    lower_stage_opening = LEVELS["travel_mm"] - DEFAULTS["stack_mm"]
    return {
        "upper_under_shelf_mm": upper_opening,
        "lower_under_shelf_mm": lower_opening,
        "upper_margin_mm": upper_opening - stock_with_reserve,
        "lower_margin_mm": lower_opening - stock_with_reserve,
        "under_upper_stage_mm": lower_stage_opening,
        "lower_stage_margin_mm": lower_stage_opening - stock_with_reserve,
    }


def verify_study(study: dict) -> None:
    """Retain the measured base geometry and the failed geometry as regressions."""
    deck, stage, guide = (study[name] for name in ("deck", "stage", "guide"))
    clearance = study["clearance"]
    west = study["placements"]["west"]
    if deck["x_mm"] != stage["x_mm"] or stage["gap_mm"] != 1:
        raise ValueError("Expected a tangent, same-end dock with a one-millimetre gap")
    if deck["usable_mm"] != stage["usable_mm"] or clearance["remaining_mm"] <= 0:
        raise ValueError("The historical consist and stopping allowance must fit all three berths")
    if (
        min(
            clearance["upper_margin_mm"],
            clearance["lower_margin_mm"],
            clearance["lower_stage_margin_mm"],
        )
        <= 0
    ):
        raise ValueError("The base vertical screen must pass at both landings")
    if (
        clearance["deck_over_shelf_length_mm"] != 210
        or clearance["stage_over_shelf_length_mm"] != 0
    ):
        raise ValueError("Expected south-deck shelf overlap and open-aisle staging")
    if (
        not study["plan_tracks"]["deck"]
        or study["plan_tracks"]["stage"]
        or clearance["door_gap_mm"] != 150
        or any(
            post["under_shelf"]
            or post["r13_stock_projections"]
            or post["door_clearance_mm"] <= 0
            or post["deck_gap_mm"] != 10
            for post in guide["posts"]
        )
    ):
        raise ValueError("The rail or door projections or candidate guide pockets changed")
    if (
        clearance["straight_shortfall_mm"] != 502
        or study["counterexamples"]["deeper_underside"]["upper_margin_mm"] != -5
        or west["clearance"]["stage_west_gap_mm"] >= 0
        or not any(post["under_shelf"] for post in west["guide"]["posts"])
    ):
        raise ValueError(
            "Expected the straight through, deeper underside and western upright failures"
        )


def build_study() -> dict:
    reference = accepted_reference()
    central = placement(reference, CENTRAL_X)
    west = placement(reference, WEST_X)
    deck, stage = central["deck"], central["stage"]
    room = reference.features["ROOM"]
    room_length = max(y for _, y in room) - min(y for _, y in room)
    straight_length = deck["length_mm"] + 2 * (stage["length_mm"] + stage["gap_mm"])
    study = {
        "source": R13_SHA256,
        "features": {name: compact(reference.features[name]) for name in FEATURES_TO_DRAW},
        "tracks": {name: compact(points) for name, points in reference.tracks.items()},
        **central,
        "clearance": {
            **central["clearance"],
            **vertical_clearance(DEFAULTS["board_mm"]),
            "remaining_mm": round(deck["usable_mm"] - TRAIN - STAGE_ALLOWANCE, 3),
            "straight_required_mm": straight_length,
            "straight_shortfall_mm": straight_length - room_length,
            "room_ns_mm": room_length,
        },
        "levels": LEVELS,
        "defaults": DEFAULTS,
        "placements": {"central": central, "west": west},
        "counterexamples": {
            "deeper_underside": {"board_mm": 60, **vertical_clearance(60)},
            "nominal_berth_length_train": {
                "train_mm": deck["usable_mm"],
                "remaining_mm": -STAGE_ALLOWANCE,
            },
        },
    }
    verify_study(study)
    return study


def checker_html(study: dict) -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("@DATA@") != 1:
        raise ValueError("The checker template must contain exactly one embedded-data placeholder")
    payload = json.dumps(study, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    return template.replace("@DATA@", payload)


def main() -> None:
    from maryport_train_elevator_drawing import study_svg

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed study assets")
    args = parser.parse_args()
    study = build_study()
    for name, content in (
        ("maryport-train-elevator.html", checker_html(study)),
        ("maryport-train-elevator.svg", study_svg(study)),
    ):
        output = ASSETS / name
        if args.check:
            if not output.is_file() or output.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with playbook/maryport_train_elevator.py")
        else:
            output.write_text(content, encoding="utf-8")

    bridge = study["clearance"]
    print(f"Maryport R13 {study['source']}")
    print(
        f"Elevator travel {study['levels']['travel_mm']:g} mm, "
        f"usable lift/berth {study['deck']['usable_mm']:g} mm, "
        f"train plus stop allowance leaves {bridge['remaining_mm']:.3f} mm"
    )
    print(
        f"Top stock margin {bridge['upper_margin_mm']:g} mm, "
        f"lowest stage stock margin {bridge['lower_stage_margin_mm']:g} mm, "
        f"nearest door sweep {bridge['door_gap_mm']:g} mm"
    )
    print(
        f"Guide/fascia gaps at y={bridge['aisle_y_mm']} mm: "
        f"{bridge['guide_west_gap_mm']:g} west / {bridge['guide_east_gap_mm']:g} east; "
        f"straight three-berth alternative exceeds room by {bridge['straight_shortfall_mm']:g} mm"
    )


if __name__ == "__main__":
    main()
