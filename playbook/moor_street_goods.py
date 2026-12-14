"""Generate the two-level Moor Street wagon-lift study."""

from argparse import ArgumentParser
from dataclasses import dataclass, replace
from math import cos, isclose, sin
from typing import Literal

from futers_clearances import TrackGap, full_extent, stage_strips
from futers_curve_geometry import Plan, Stage, horizontal
from futers_study_drawing import developed_path, filled, screen_path
from illustrations import ASSETS, COPPER, INK, MUTED, TEAL, arrow, document, dot, label, panel, rail
from moor_street_worked import (
    DECK_LENGTH as PASSENGER_DECK_LENGTH,
)
from moor_street_worked import (
    DECK_WIDTH as PASSENGER_DECK_WIDTH,
)
from moor_street_worked import (
    LANDINGS,
    MODULE_OVERHANG,
    deck_frame,
    deck_road,
    make_study,
    verify_release,
)

from railway_track_planner.geometry import Point

UPPER_GOODS = 295.0
LOWER_B = 355.0
UPPER_EDGE = 325.0
FRONT_EDGE = 420.0
TRANSFER_STATION = 2235.0
RAIL_GAP = 1.0
DECK_LENGTH = 120.0
END_RESERVE = 8.0
RAILHEAD_DROP = 108.0
UPPER_STACK = 16.0
WAGON_ENVELOPE = 50.0
WAGON_LENGTH = 72.0
WAGON_ALLOWANCE = 20.0
PILOT_LENGTH = 90.0
GOODS_STAGE = 460.0
LOWER_BUFFERS = (1030.0, 1250.0)
ASSET = ASSETS / "moor-street-two-level.svg"
Landing = Literal["upper", "lower"]
Alignment = Literal["A", "B"]


@dataclass(frozen=True)
class TransferState:
    """Route permits for the cage and lower table at their discrete stops."""

    cage_at: Landing | None
    cage_locked: bool
    table_at: Alignment | None
    table_locked: bool

    def upper_to_cage(self, *, clear: bool) -> bool:
        return self.cage_at == "upper" and self.cage_locked and clear

    def cage_to_table(self, *, clear: bool) -> bool:
        return (
            self.cage_at == "lower"
            and self.cage_locked
            and self.table_at == "A"
            and self.table_locked
            and clear
        )

    def table_to_siding(self, siding: Alignment, *, clear: bool) -> bool:
        return self.table_at == siding and self.table_locked and clear


def permits_transfer(
    first: float, last: float, *, wagons: int, stops_raised: bool, mouths_protected: bool
) -> bool:
    return (
        wagons == 1
        and stops_raised
        and mouths_protected
        and END_RESERVE <= first < last <= DECK_LENGTH - END_RESERVE
    )


def frame(plan: Plan, along: float, across: float) -> Point:
    anchor = plan.project(Point(TRANSFER_STATION, UPPER_GOODS))
    heading = (TRANSFER_STATION - plan.length / 2) / plan.scenic_radius
    return Point(
        anchor.x + along * cos(heading) - across * sin(heading),
        anchor.y + along * sin(heading) + across * cos(heading),
    )


TABLE_START = RAIL_GAP
TABLE_END = TABLE_START + DECK_LENGTH
CAGE_START = TABLE_END + RAIL_GAP
CAGE_END = CAGE_START + DECK_LENGTH
TABLE_THROW = LOWER_B - UPPER_GOODS
USABLE = DECK_LENGTH - 2 * END_RESERVE


def span(plan: Plan, start: float, end: float, across: float = 0) -> tuple[Point, Point]:
    return frame(plan, start, across), frame(plan, end, across)


def housing(plan: Plan, start: float, end: float, low: float, high: float) -> tuple[Point, ...]:
    return tuple(
        frame(plan, along, across)
        for along, across in ((start, low), (end, low), (end, high), (start, high))
    )


def verify_transfer() -> None:
    upper = TransferState("upper", True, "B", True)
    lower = TransferState("lower", True, "A", True)
    travelling = TransferState(None, False, None, False)
    other_side = TransferState("lower", True, "B", True)
    cage_free = TransferState("lower", False, "A", True)
    table_free = TransferState("lower", True, "A", False)
    cases = (
        upper.upper_to_cage(clear=True)
        and not upper.upper_to_cage(clear=False)
        and not upper.cage_to_table(clear=True)
        and not lower.upper_to_cage(clear=True)
        and lower.cage_to_table(clear=True)
        and not lower.cage_to_table(clear=False)
        and not travelling.upper_to_cage(clear=True)
        and not travelling.cage_to_table(clear=True)
        and not other_side.cage_to_table(clear=True)
        and not cage_free.cage_to_table(clear=True)
        and not table_free.cage_to_table(clear=True)
        and lower.table_to_siding("A", clear=True)
        and other_side.table_to_siding("B", clear=True)
        and not other_side.table_to_siding("A", clear=True)
        and not other_side.table_to_siding("B", clear=False)
        and not table_free.table_to_siding("A", clear=True)
    )
    if not cases:
        raise ValueError("Lift and wagon table route permits failed")

    centred = (DECK_LENGTH - WAGON_LENGTH) / 2
    for first, last, wagons, stops, protected, expected in (
        (centred, centred + WAGON_LENGTH, 1, True, True, True),
        (-1, 120, 1, True, True, False),
        (4, 116, 1, True, True, False),
        (24, 96, 2, True, True, False),
        (24, 96, 1, False, True, False),
        (24, 96, 1, True, False, False),
    ):
        if (
            permits_transfer(
                first, last, wagons=wagons, stops_raised=stops, mouths_protected=protected
            )
            != expected
        ):
            raise ValueError("Wagon restraint cases failed")
    if not WAGON_LENGTH + WAGON_ALLOWANCE <= USABLE < 88 + WAGON_ALLOWANCE:
        raise ValueError("The intended wagon and overlength example must differ")


def draw() -> tuple[str, str]:
    base = make_study()
    verify_transfer()
    if base.module is None:
        raise ValueError("The passenger traverser is needed")
    upper_road = horizontal(0, TRANSFER_STATION, UPPER_GOODS)
    lower_roads = tuple(
        horizontal(start, TRANSFER_STATION, y)
        for start, y in zip(LOWER_BUFFERS, (UPPER_GOODS, LOWER_B), strict=True)
    )
    plan = replace(
        base.plan,
        depth=FRONT_EDGE,
        datum_y=LOWER_B,
        runs=(*base.plan.runs, upper_road, *lower_roads),
        stages=(*base.plan.stages, Stage("Goods staging", UPPER_GOODS, GOODS_STAGE)),
    )
    # The passenger throat is developed on the enlarged scene. The new
    # innermost road is the datum for the conservative radius bound.
    plan.verify()
    verify_release(replace(base, plan=plan))
    stage_outlines = stage_strips(plan)
    passenger_throw = LANDINGS["R"] - LANDINGS["P1"]
    passenger_half_width = PASSENGER_DECK_WIDTH / 2 + MODULE_OVERHANG
    traverser = tuple(
        deck_frame(plan, along, across)
        for along, across in (
            (1, -passenger_half_width),
            (1 + PASSENGER_DECK_LENGTH + MODULE_OVERHANG, -passenger_half_width),
            (1 + PASSENGER_DECK_LENGTH + MODULE_OVERHANG, passenger_throw + passenger_half_width),
            (1, passenger_throw + passenger_half_width),
        )
    )
    cage = housing(plan, CAGE_START - 3, CAGE_END + 9, -29, 29)
    table = housing(plan, TABLE_START, TABLE_END + 1, -26, TABLE_THROW + 26)
    extent = full_extent(plan, stage_outlines, (*traverser, *cage, *table))
    if extent.depth >= 600:
        raise ValueError("Footprint must be strictly below the exercise depth")
    high_gap = TrackGap("Upper goods and engine release", 1950, 215, UPPER_GOODS).body_gap(plan)
    low_gap = TrackGap("Lower shed roads", 2000, UPPER_GOODS, LOWER_B).body_gap(plan)
    if min(high_gap, low_gap) < 6:
        raise ValueError("Parallel body envelopes do not clear")

    rail_angles = (TRANSFER_STATION - plan.length / 2) / plan.scenic_radius
    dx, dy = RAIL_GAP * cos(rail_angles), RAIL_GAP * sin(rail_angles)
    for across, road in zip((0, TABLE_THROW), lower_roads, strict=True):
        landing = plan.project(road.points[-1])
        end, _ = span(plan, RAIL_GAP, TABLE_END, across)
        if end.distance_to(Point(landing.x + dx, landing.y + dy)) > 1e-8:
            raise ValueError("Table rail mouth must align with the fixed siding tangent")
    for left, right in ((TABLE_END, CAGE_START), (0, TABLE_START)):
        first, second = span(plan, left, right)
        if not isclose(first.distance_to(second), RAIL_GAP):
            raise ValueError("Moving road and fixed mouth have lost the intended joint gap")

    lower_lengths = tuple(
        (TRANSFER_STATION - buffer - 2 * 25) * plan.scale_at(y)
        for buffer, y in zip(LOWER_BUFFERS, (UPPER_GOODS, LOWER_B), strict=True)
    )
    goods_berth = (TRANSFER_STATION - 2 * 30) * plan.scale_at(UPPER_GOODS)
    headroom = RAILHEAD_DROP - UPPER_STACK
    required_cut = PILOT_LENGTH + 2 * WAGON_LENGTH + 20
    if min(goods_berth, GOODS_STAGE) < required_cut or min(lower_lengths) < WAGON_LENGTH + 20:
        raise ValueError("Goods train or intended wagon does not fit its secure stopping limits")
    if headroom - WAGON_ENVELOPE < 35:
        raise ValueError("Under-deck clearance does not leave the intended access margin")

    title = "Moor Street with a working wagon lift"
    subtitle = "Two passenger roads above a two-road goods shed · 00-BF"
    scale = 1150 / extent.width

    def upper_view(point: Point) -> tuple[float, float]:
        return 85 + (point.x - extent.left) * scale, 200 + point.y * scale

    def lower_view(point: Point) -> tuple[float, float]:
        x, y = upper_view(point)
        return x, y + 315

    def shape(plan_projection, x0, x1, y0, y1, fill, edge):
        corners = Point(x0, y0), Point(x1, y0), Point(x1, y1), Point(x0, y1), Point(x0, y0)
        return filled(developed_path(corners, plan, plan_projection), fill, edge)

    def note(projection, model_point, caption, dx=0, dy=0, *, colour=TEAL):
        x, y = projection(model_point)
        return dot(round(x), round(y), colour, 3) + label(
            round(x) + dx, round(y) + dy, caption, "small"
        )

    parts = [
        panel(36, 112, 1248, 300),
        panel(36, 427, 1248, 300),
        panel(36, 742, 730, 298),
        panel(782, 742, 502, 298),
        label(58, 151, "Upper level · passenger and goods", "heading"),
        label(58, 175, "Passenger and goods leads reach separate staging roads.", "note"),
        rail(f"M 58 384 h {200 * scale:.2f} m -{200 * scale:.2f} -5 v 10", MUTED, 1.2),
        rail(f"M {58 + 200 * scale:.2f} 379 v 10", MUTED, 1.2),
        label(round(70 + 200 * scale), 389, "200 mm · both plans", "small"),
        label(1257, 151, f"{extent.width:,.1f} × {extent.depth:.1f} mm overall", "label", "end"),
        label(
            1257,
            175,
            f"R{plan.minimum_radius_bound():.0f} conservative radius floor",
            "note",
            "end",
        ),
        label(58, 466, "Lower level · cutaway Shed A", "heading"),
        label(
            58,
            490,
            "Shared horizontal scale and lift position. Operator stands along the front.",
            "note",
        ),
        shape(upper_view, 0, plan.length, 0, FRONT_EDGE, "#f0ece2", "#aca490"),
        shape(upper_view, 0, plan.length, 0, UPPER_EDGE, "#e4e9d8", "#8c9a83"),
        shape(lower_view, 0, plan.length, 0, FRONT_EDGE, "#f0ece2", "#aca490"),
        shape(lower_view, 960, 2275, 252, FRONT_EDGE, "#eadbc8", "#aa8e6e"),
    ]
    for strip in plan.strips:
        parts.append(
            shape(upper_view, strip.x0, strip.x1, strip.y0, strip.y1, "#c9b494", "#9f8d75")
        )
    for stage, colour in zip(stage_outlines, (INK, TEAL), strict=True):
        parts.extend(
            (
                filled(screen_path(stage.outline, upper_view), "#ede7da", "#a79e89"),
                rail(screen_path(stage.centreline, upper_view), colour, 1.8, dash="5 4"),
            )
        )
        parts.append(note(upper_view, stage.centreline[0], stage.name, 0, -10, colour=colour))

    for run in base.plan.runs:
        parts.append(rail(developed_path(run.points, plan, upper_view), INK, 2.1))
    for index, switch in enumerate(plan.switches):
        offset = -12 if index == 0 else 21
        parts.append(
            note(upper_view, plan.project(switch.at), f"B{switch.number}", -8, offset, colour=INK)
        )
    for identity, y in LANDINGS.items():
        parts.append(note(upper_view, plan.project(Point(2220, y)), identity, -10, -9, colour=INK))
    parts.extend(
        (
            filled(screen_path(traverser, upper_view), "#e5d8c7", "#99785d"),
            rail(screen_path(deck_road(plan, "P1"), upper_view), INK, 2),
            rail(screen_path(deck_road(plan, "P2"), upper_view), MUTED, 1.3, dash="3 3"),
            rail(screen_path(deck_road(plan, "R"), upper_view), MUTED, 1.3, dash="3 3"),
            rail(developed_path(upper_road.points, plan, upper_view), TEAL, 2.6),
            rail(screen_path(span(plan, 0, TABLE_END), upper_view), TEAL, 2.6),
            note(upper_view, plan.project(Point(1170, UPPER_GOODS)), "Upper goods road", -20, 21),
            note(upper_view, frame(plan, 192, 0), "Wagon lift", -10, 22, colour=COPPER),
            note(upper_view, deck_road(plan, "R")[1], "Loco traverser", -84, -21, colour=INK),
        )
    )
    for identity, road, y, station, offset in zip(
        ("A", "B"), lower_roads, (UPPER_GOODS, LOWER_B), (1600, 1750), (-12, 16), strict=True
    ):
        parts.extend(
            (
                rail(developed_path(road.points, plan, lower_view), TEAL, 2.6),
                note(
                    lower_view,
                    plan.project(Point(station, y)),
                    f"Shed road {identity}",
                    -40,
                    offset,
                ),
            )
        )

    parts.extend(
        (
            filled(screen_path(table, lower_view), "#e4cec0", COPPER),
            rail(screen_path(span(plan, TABLE_START, TABLE_END), lower_view), TEAL, 2.4),
            rail(
                screen_path(span(plan, TABLE_START, TABLE_END, TABLE_THROW), lower_view),
                TEAL,
                1.4,
                dash="3 3",
            ),
            note(lower_view, frame(plan, 75, TABLE_THROW), "Wagon table", 21, 14, colour=COPPER),
            note(lower_view, frame(plan, 192, 0), "Wagon lift", 17, -12, colour=COPPER),
            label(
                58,
                699,
                "Opening gives direct access to both shed roads and the transfer table.",
                "small",
            ),
        )
    )
    for projection in (upper_view, lower_view):
        parts.append(filled(screen_path(cage, projection), "#dccabd", COPPER))
        parts.append(rail(screen_path(span(plan, CAGE_START, CAGE_END), projection), COPPER, 2.3))

    parts.extend(
        (
            label(58, 780, "Section at the lift · same shaft, two landings", "heading"),
            label(58, 806, "The cage is shown locked at each end of travel.", "note"),
            '<rect x="94" y="858" width="284" height="16" fill="#dacbb5"/>',
            '<rect x="356" y="858" width="140" height="108" fill="none" stroke="#b68f7b" stroke-dasharray="5 4"/>',
            '<rect x="94" y="966" width="420" height="14" fill="#dccdb7"/>',
            rail("M 94 858 H 355 M 94 966 H 355", TEAL, 2.3),
            rail("M 356 858 H 477 M 356 966 H 477", COPPER, 3.1),
            '<rect x="380" y="842" width="72" height="16" rx="2" fill="#a64b2e"/>',
            '<rect x="380" y="950" width="72" height="16" rx="2" fill="#a64b2e"/>',
            arrow("M 517 864 V 960", COPPER),
            label(535, 917, "108 mm travel", "label"),
            label(103, 843, "Upper goods railhead", "small"),
            label(103, 952, "Lower wagon table", "small"),
            label(58, 1014, "92 mm clear below the upper deck before local intrusions.", "note"),
            label(806, 780, "One wagon at a time", "heading"),
            label(806, 826, "72 mm wagon · 20 mm stopping allowance", "note"),
            label(806, 860, "104 mm usable on cage and table", "label"),
            label(806, 904, "1  Lock at the upper landing. Load and secure.", "note"),
            label(806, 934, "2  Lower and lock. Transfer onto the aligned table.", "note"),
            label(806, 964, "3  Index the table, then draw the wagon into A or B.", "note"),
            label(806, 1014, "Protect unused mouths at every stage.", "small"),
        )
    )
    drawing = document(
        1320,
        1070,
        title,
        subtitle,
        "".join(parts),
        description=(
            "Matched upper and lower plans show the passenger traverser, "
            "wagon lift, lower wagon table and two shed roads. A section shows "
            "the 108 mm vertical transfer and 92 mm nominal under-deck space."
        ),
    )
    report = (
        f"{extent.width:.1f} × {extent.depth:.1f} mm overall · "
        f"R{plan.minimum_radius_bound():.1f} conservatively · "
        f"upper/lower parallel body gaps {high_gap:.1f}/{low_gap:.1f} mm · "
        f"lower berths {lower_lengths[0]:.1f}/{lower_lengths[1]:.1f} mm · "
        f"upper goods berth {goods_berth:.1f} mm"
    )
    return drawing, report


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed drawing")
    args = parser.parse_args()
    svg, results = draw()
    if args.check:
        if ASSET.read_text(encoding="utf-8") != svg:
            parser.exit(1, f"Regenerate {ASSET.name}\n")
    else:
        ASSET.write_text(svg, encoding="utf-8")
    print(results)


if __name__ == "__main__":
    main()
