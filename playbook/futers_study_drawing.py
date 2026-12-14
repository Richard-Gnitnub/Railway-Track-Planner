"""Render checked Futers planning centre-lines and their dimensional schedules."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import pairwise
from math import ceil

from futers_clearances import (
    PASSING_ALLOWANCE,
    PLATFORM_ALLOWANCE,
    REFERENCE_CENTRES,
    TEST_BODY_WIDTH,
    Extent,
    PlatformEdge,
    StageStrip,
    TrackGap,
    full_extent,
    passing_gap,
    radius_at,
    stage_strips,
)
from futers_curve_geometry import Plan
from illustrations import COPPER, INK, MUTED, TEAL, WHITE, document, dot, label, panel, rail

from railway_track_planner.geometry import Point

Projection = Callable[[Point], tuple[float, float]]


@dataclass(frozen=True)
class Capacity:
    name: str
    usable: float
    required: float


@dataclass(frozen=True)
class MovableStage:
    name: str
    outline: tuple[Point, ...]
    aligned: tuple[tuple[Point, ...], ...]
    other: tuple[tuple[Point, ...], ...] = ()


@dataclass(frozen=True)
class Study:
    plan: Plan
    gaps: tuple[TrackGap, ...]
    platforms: tuple[PlatformEdge, ...] = ()
    moves: tuple[Capacity, ...] = ()
    module: MovableStage | None = None
    stage_half_width: float = 25.0
    road_labels_above: bool = False

    def limits(self) -> tuple[tuple[StageStrip, ...], Extent]:
        self.plan.verify()
        if any(switch.number not in (6, 7, 8, "Y 1:6", "DS 1:6") for switch in self.plan.switches):
            raise ValueError(f"{self.plan.name}: turnout outside the exercise range")
        staging = stage_strips(self.plan, self.stage_half_width)
        outline = self.module.outline if self.module else ()
        return staging, full_extent(self.plan, staging, outline)

    def capacities(self) -> tuple[Capacity, ...]:
        return (
            tuple(
                Capacity(road.name, self.plan.standing_length(road), road.required)
                for road in self.plan.roads
            )
            + self.moves
        )


def screen_path(points: Iterable[Point], project: Projection) -> str:
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in map(project, points))


def developed_path(points: tuple[Point, ...], plan: Plan, project: Projection) -> str:
    world = []
    for first, last in pairwise(points):
        count = max(1, ceil(first.distance_to(last) / 10))
        world.extend(
            plan.project(
                Point(
                    first.x + (last.x - first.x) * t / count,
                    first.y + (last.y - first.y) * t / count,
                )
            )
            for t in range(count)
        )
    world.append(plan.project(points[-1]))
    return screen_path(world, project)


def filled(path: str, fill: str, stroke: str) -> str:
    return f'<path d="{path} Z" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'


def short_name(name: str) -> str:
    return name.split(" · ")[0]


def draw_plan(study: Study, staging: tuple[StageStrip, ...], extent: Extent) -> str:
    plan = study.plan
    scale = min(1058 / extent.width, 226 / extent.depth)
    top = 216 + (226 - extent.depth * scale) / 2

    def world(point: Point) -> tuple[float, float]:
        return 64 + (point.x - extent.left) * scale, top + (extent.high - point.y) * scale

    def anchor(point: Point) -> tuple[int, int]:
        x, y = world(plan.project(point))
        return round(x), round(y)

    def strip(x0: float, x1: float, y0: float, y1: float) -> str:
        return developed_path(
            (Point(x0, y0), Point(x1, y0), Point(x1, y1), Point(x0, y1), Point(x0, y0)),
            plan,
            world,
        )

    parts = [
        panel(36, 112, 1248, 397),
        label(58, 151, f"{extent.depth:.1f} mm deep with staging", "heading"),
        label(478, 151, f"R{plan.minimum_radius_bound():.1f} running-radius floor", "heading"),
        label(922, 151, f"R{plan.scenic_radius:,.0f} scene datum", "heading"),
        label(58, 177, "600 mm maximum", "small"),
        label(478, 177, "500 mm minimum · conservative bound", "small"),
        label(922, 177, f"{extent.width:,.0f} mm overall length", "small"),
        filled(strip(0, plan.length, 0, plan.depth), "#e4e9d8", "#8c9a83"),
    ]
    for band in plan.strips:
        parts.append(filled(strip(band.x0, band.x1, band.y0, band.y1), "#ccb48f", "#8f7859"))
    for stage in staging:
        parts.append(filled(screen_path(stage.outline, world), "#ece7d8", "#a49b89"))
    if study.module:
        parts.append(filled(screen_path(study.module.outline, world), "#e5d8c7", "#99785d"))
        for moving in study.module.other:
            parts.append(rail(screen_path(moving, world), COPPER, 1.6, dash="4 4"))
        for aligned in study.module.aligned:
            parts.append(rail(screen_path(aligned, world), TEAL, 2))
        mx, my = zip(*(world(point) for point in study.module.outline), strict=True)
        parts.append(
            label(
                round((min(mx) + max(mx)) / 2),
                round(min(my)) - 10,
                study.module.name,
                "small",
                "middle",
            )
        )

    for stage in staging:
        parts.append(rail(screen_path(stage.centreline, world), MUTED, 1.8, dash="6 4"))
        if not study.module or "traverser" not in stage.name.lower():
            x, y = world(stage.centreline[0])
            inset = -4 if stage.at_exit else 4
            parts.append(
                label(
                    round(x) + inset,
                    round(y) - 8,
                    stage.name,
                    "small",
                    "end" if stage.at_exit else "start",
                )
            )

    shapes = [developed_path(run.points, plan, world) for run in plan.runs]
    parts.extend(rail(path, "#b4bda6", 6) for path in shapes)
    parts.extend(rail(path, INK, 2.15) for path in shapes)
    switch_labels: list[tuple[int, int]] = []
    for index, switch in enumerate(plan.switches):
        x, y = anchor(switch.at)
        offers = (-25, 32, -50, 57) if index % 2 == 0 else (32, -25, 57, -50)
        shift = next(
            (
                offset
                for offset in offers
                if all(abs(x - px) >= 82 or abs(y + offset - py) >= 23 for px, py in switch_labels)
            ),
            offers[0],
        )
        switch_labels.append((x, y + shift))
        text = f"B{switch.number}" if isinstance(switch.number, int) else switch.number
        caption = text if text.startswith(f"{switch.id} ") else f"{switch.id} · {text}"
        parts.extend(
            (
                dot(x, y, TEAL, 4),
                rail(f"M {x} {y} v {shift * 0.68:.1f}", TEAL, 1),
                f'<rect x="{x - 39}" y="{y + shift - 16}" width="78" height="21" rx="4" fill="{WHITE}"/>',
                label(x, y + shift, caption, "small", "middle"),
            )
        )

    for road in plan.roads:
        clear_x, clear_y = anchor(Point(road.start, road.y))
        stop_x, stop_y = anchor(Point(road.stop, road.y))
        parts.append(rail(f"M {clear_x} {clear_y - 5} v 10", TEAL, 2))
        parts.append(rail(f"M {stop_x} {stop_y - 4} v 8", INK, 1.4))
        if road.stop >= plan.length * 0.75:
            if study.road_labels_above:
                parts.append(label(stop_x - 9, stop_y - 6, short_name(road.name), "small", "end"))
            else:
                parts.append(label(stop_x + 7, stop_y + 4, short_name(road.name), "small"))
        elif 0 < road.stop < road.start:
            parts.append(label(stop_x - 8, stop_y - 8, short_name(road.name), "small", "end"))

    for gap in study.gaps:
        x0, y0 = anchor(Point(gap.station, gap.low_y))
        x1, y1 = anchor(Point(gap.station, gap.high_y))
        parts.extend(
            (
                rail(
                    f"M {x0} {y0} L {x1} {y1} M {x0 - 3} {y0} h 6 M {x1 - 3} {y1} h 6", COPPER, 1.2
                ),
                label(
                    round((x0 + x1) / 2 + 9),
                    round((y0 + y1) / 2 + 4),
                    f"{gap.centre_spacing(plan):g}",
                    "small",
                ),
            )
        )
    ruler = 200 * scale
    parts.extend(
        (
            rail(f"M 63 476 h {ruler:.2f} M 63 472 v 8 M {63 + ruler:.2f} 472 v 8", INK, 1.3),
            label(round(74 + ruler), 481, "200 mm", "small"),
            rail("M 399 470 v 12", TEAL, 1.8),
            rail("M 410 470 v 12", INK, 1.4),
            label(424, 481, "Clear and stopping limits", "small"),
            label(1258, 481, "Centres and lengths in model millimetres", "small", "end"),
        )
    )
    return "".join(parts)


def study_svg(
    study: Study, *, additional_panel: Callable[[int], tuple[str, int]] | None = None
) -> str:
    plan = study.plan
    staging, extent = study.limits()
    verified = tuple((gap, gap.body_gap(plan)) for gap in study.gaps)
    margins = tuple((edge, edge.clearance(plan)) for edge in study.platforms)
    staged = tuple(
        (
            f"{first.name} / {last.name}, staging",
            first.centreline[1].distance_to(last.centreline[1]),
        )
        for at_exit in (False, True)
        for first, last in pairwise(
            sorted(
                (strip for strip in staging if strip.at_exit == at_exit),
                key=lambda strip: strip.centreline[1].y,
            )
        )
    )
    capacity = study.capacities()
    if any(clearance < PASSING_ALLOWANCE for _, clearance in verified):
        raise ValueError(f"{plan.name}: passing clearance below {PASSING_ALLOWANCE:g} mm")
    if any(clearance < PLATFORM_ALLOWANCE for _, clearance in margins):
        raise ValueError(f"{plan.name}: platform clearance below {PLATFORM_ALLOWANCE:g} mm")
    if any(spacing - TEST_BODY_WIDTH < PASSING_ALLOWANCE for _, spacing in staged):
        raise ValueError(f"{plan.name}: insufficient spacing on straight staging")
    if any(item.usable < item.required for item in capacity):
        raise ValueError(f"{plan.name}: failed standing or reversal length")

    row = 26
    measured_rows = len(verified) + len(margins) + len(staged)
    count = max(measured_rows + 1, len(capacity))
    height = 122 + count * row
    body = [
        draw_plan(study, staging, extent),
        panel(36, 530, 635, height),
        panel(687, 530, 597, height),
        label(58, 568, "Spacing and body clearance", "heading"),
        label(58, 595, "260 × 37 mm test bodies · 186 mm between pivots", "note"),
        label(650, 623, "Centres or setback / body gap", "small", "end"),
        label(711, 568, "Standing and reversal lengths", "heading"),
        label(711, 595, "Measured between provisional limits", "note"),
        label(1145, 623, "Usable", "small", "end"),
        label(1258, 623, "Required", "small", "end"),
    ]
    for index, (gap, clear) in enumerate(verified):
        y = 648 + row * index
        body.extend(
            (
                label(58, y, gap.name, "note"),
                label(650, y, f"{gap.centre_spacing(plan):g} / {clear:.1f} mm", "label", "end"),
            )
        )
    for index, (edge, clear) in enumerate(margins, start=len(verified)):
        y = 648 + row * index
        body.extend(
            (
                label(58, y, edge.name, "note"),
                label(650, y, f"{edge.setback():g} / {clear:.1f} mm", "label", "end"),
            )
        )
    for index, (name, spacing) in enumerate(staged, start=len(verified) + len(margins)):
        y = 648 + row * index
        body.extend(
            (
                label(58, y, name, "note"),
                label(
                    650, y, f"{spacing:.1f} / {spacing - TEST_BODY_WIDTH:.1f} mm", "label", "end"
                ),
            )
        )
    tightest = min(radius_at(plan, gap.high_y) for gap, _ in verified)
    reference = passing_gap(tightest, REFERENCE_CENTRES)
    judgment = "below" if reference < PASSING_ALLOWANCE else "above"
    body.append(
        label(
            58,
            648 + row * measured_rows,
            f"44.67 mm comparison · {reference:.1f} mm body gap, {judgment} the 6 mm allowance",
            "small",
        )
    )
    for index, item in enumerate(capacity):
        y = 648 + row * index
        body.extend(
            (
                label(711, y, item.name, "note"),
                label(1145, y, f"{item.usable:.1f}", "label", "end"),
                label(1258, y, f"{item.required:g} mm", "note", "end"),
            )
        )
    floor = 530 + height
    if additional_panel is not None:
        markup, panel_height = additional_panel(floor + 20)
        body.append(markup)
        floor += 20 + panel_height
    body.append(
        label(
            37,
            floor + 26,
            "Planning centre-lines · Verify fitted turnout fouling and coupling sweep in TrackTemplate.",
            "note",
        )
    )
    return document(
        1320,
        floor + 42,
        plan.name,
        f"{plan.subtitle} · 00-BF",
        "".join(body),
        description=f"{plan.name}. Dimensioned centre-line study and capacity checks.",
    )
