"""Generate or verify worked Minories permutations and their route diagrams."""

from __future__ import annotations

import argparse
from dataclasses import dataclass

from futers_clearances import PlatformEdge, TrackGap
from futers_curve_geometry import Plan
from futers_studies import load_templates
from futers_study_drawing import Capacity, Study, screen_path, study_svg
from futers_worked import Template
from illustrations import ASSETS, INK, LINE, TEAL, dot, label, panel, rail
from minories_freight import FREIGHT_STAGE_REQUIRED, freight_through
from minories_geometry import ARRIVAL_Y, DEPARTURE_Y, STANDING_REQUIRED, THIRD_ROAD_Y
from minories_parcels import PARCELS_REQUIRED, parcels
from minories_single import SINGLE_LEAD_TOWARDS_PLATFORMS, single_lead
from minories_slip import SLIP_CENTRE, SLIP_LINKS, SWITCH_HALF_SPAN, slip_geometry, slip_throat
from minories_worked import PLATFORMS, TOWARDS_PLATFORMS, shortest_route

from railway_track_planner.geometry import Point

Links = tuple[tuple[str, str], ...]
Route = tuple[str, ...]


@dataclass(frozen=True)
class Permutation:
    filename: str
    study: Study
    links: Links
    arrival: str
    departure: str
    independent_pairs: int
    notes: tuple[str, ...]


def reverse_links(links: Links) -> Links:
    return tuple((stop, start) for start, stop in links)


def passenger_moves(permutation: Permutation) -> tuple[tuple[Route, ...], tuple[Route, ...]]:
    arrivals = tuple(
        shortest_route(permutation.arrival, road, permutation.links) for road in PLATFORMS
    )
    departures = tuple(
        shortest_route(road, permutation.departure, reverse_links(permutation.links))
        for road in PLATFORMS
    )
    switches = {switch.id for switch in permutation.study.plan.switches}
    if any(not route or not set(route[1:-1]) <= switches for route in (*arrivals, *departures)):
        raise ValueError(f"{permutation.study.plan.name}: required passenger route is missing")
    disjoint = sum(set(a).isdisjoint(d) for a in arrivals for d in departures)
    if disjoint != permutation.independent_pairs:
        raise ValueError(f"{permutation.study.plan.name}: passenger overlap result changed")
    return arrivals, departures


def passenger_stages(plan: Plan) -> tuple[Capacity, ...]:
    return tuple(
        Capacity(f"{stage.name} stage", stage.length, STANDING_REQUIRED)
        for stage in plan.stages
        if not stage.at_exit
    )


def terminal_edges(plan: Plan) -> tuple[PlatformEdge, ...]:
    side, island = plan.strips[:2]
    return (
        PlatformEdge("P1 platform edge", DEPARTURE_Y, side.y1),
        PlatformEdge("P2 island edge", ARRIVAL_Y, island.y0),
        PlatformEdge("P3 island edge", THIRD_ROAD_Y, island.y1),
    )


def single_permutation(templates: dict[int, Template]) -> Permutation:
    plan = single_lead(templates)
    links = (*SINGLE_LEAD_TOWARDS_PLATFORMS, ("H", "XA2"))
    if shortest_route("H", "P1", links) != ("H", "XA2", "P1") or shortest_route("C", "H", links):
        raise ValueError("The single-lead pocket must be worked via P1")
    return Permutation(
        "minories-single-lead.svg",
        Study(
            plan,
            (
                TrackGap("P1 / P2", 2080, DEPARTURE_Y, ARRIVAL_Y),
                TrackGap("P2 / P3 across the island", 2150, ARRIVAL_Y, THIRD_ROAD_Y),
            ),
            terminal_edges(plan),
            passenger_stages(plan),
        ),
        links,
        "C",
        "C",
        0,
        (
            "All arrivals and departures share C.",
            "The former departure road holds a light engine in H.",
            "Reach C from H by reversing on P1.",
        ),
    )


def freight_permutation(templates: dict[int, Template]) -> Permutation:
    plan = freight_through(templates)
    links = (*TOWARDS_PLATFORMS, ("P1", "E"))
    east = shortest_route("A", "E", links)
    west = shortest_route("E", "D", reverse_links(links))
    if east != ("A", "XD2", "XA1", "XA2", "P1", "E") or west != ("E", "P1", "XA2", "XD1", "D"):
        raise ValueError("Through freight must reserve P1 in both directions")
    stage = plan.stages[-1]
    return Permutation(
        "minories-through-freight.svg",
        Study(
            plan,
            (
                TrackGap("A / D approach", 65, DEPARTURE_Y, ARRIVAL_Y),
                TrackGap("P1 / P2", 2660, DEPARTURE_Y, ARRIVAL_Y),
                TrackGap("P2 / P3 across the island", 2760, ARRIVAL_Y, THIRD_ROAD_Y),
            ),
            terminal_edges(plan),
            (
                *passenger_stages(plan),
                Capacity("E freight stage", stage.length, FREIGHT_STAGE_REQUIRED),
            ),
        ),
        links,
        "A",
        "D",
        2,
        (
            "Eastbound freight uses XA, P1 and E.",
            "Westbound freight uses E, P1 and D.",
            "Occupied P1 blocks freight in both directions.",
        ),
    )


def parcels_permutation(templates: dict[int, Template]) -> Permutation:
    plan = parcels(templates)
    links = (
        *(edge for edge in TOWARDS_PLATFORMS if edge != ("XA2", "P1")),
        ("XA2", "EP"),
        ("EP", "P1"),
        ("EP", "KP"),
        ("KP", "H"),
    )
    approach = shortest_route("A", "H", links)
    departure = shortest_route("H", "D", reverse_links(links))
    yard = (("H", "KP"), ("KP", "TP"), ("TP", "Q1"), ("TP", "Q2"))
    if approach != ("A", "XD2", "XA1", "XA2", "EP", "KP", "H"):
        raise ValueError("The parcels arrival needs the station-side crossover and H")
    if departure != ("H", "KP", "EP", "XA2", "XD1", "D"):
        raise ValueError("The parcels departure must clear the P1 throat towards D")
    for road in ("Q1", "Q2"):
        if shortest_route("H", road, yard) != ("H", "KP", "TP", road):
            raise ValueError("Parcels berths must be reached by reversing on H")
    headshunt = plan.standing_length(next(road for road in plan.roads if road.name == "H"))
    room_with_pilot = headshunt - 110
    if headshunt < PARCELS_REQUIRED or room_with_pilot >= PARCELS_REQUIRED:
        raise ValueError("The coupled load should fit H only when the pilot slot is clear")
    return Permutation(
        "minories-parcels.svg",
        Study(
            plan,
            (
                TrackGap("P1 / P2", 2800, 220, 280),
                TrackGap("P2 / P3 across the island", 2850, 280, 370),
                TrackGap("H / P1", 2810, 146, 220),
                TrackGap("Q2 / Q1 across the parcels dock", 1100, 25, 95),
            ),
            (
                PlatformEdge("P1 platform edge", 220, 196),
                PlatformEdge("H / back of P1 platform", 146, 172),
                PlatformEdge("P2 island edge", 280, 304),
                PlatformEdge("P3 island edge", 370, 346),
                PlatformEdge("Q1 parcels dock", 95, 71),
                PlatformEdge("Q2 parcels dock", 25, 49),
            ),
            passenger_stages(plan),
        ),
        links,
        "A",
        "D",
        2,
        (
            "Parcels arrive in H via XA, EP and KP.",
            "Reverse the coupled cut from H into Q1 or Q2.",
            f"A pilot in H leaves {room_with_pilot:.1f} mm for a 370 mm move.",
        ),
    )


def slip_permutation(templates: dict[int, Template]) -> Permutation:
    plan = slip_throat(templates)
    geometry = slip_geometry()
    return Permutation(
        "minories-outside-slip.svg",
        Study(
            plan,
            (
                TrackGap("A / D, twin approach", 100, DEPARTURE_Y, ARRIVAL_Y),
                TrackGap("P1 / P2", 2700, DEPARTURE_Y, ARRIVAL_Y),
                TrackGap("P2 / P3 across the island", 2760, ARRIVAL_Y, THIRD_ROAD_Y),
            ),
            terminal_edges(plan),
            passenger_stages(plan),
        ),
        SLIP_LINKS,
        "A",
        "D",
        0,
        (
            f"Outside slip switches span {geometry.switch_span_mm:.0f} mm.",
            "One lock reserves both diagonals and both slip roads.",
            "Every passenger move reserves DS.",
        ),
    )


def operating_panel(top: int, permutation: Permutation) -> tuple[str, int]:
    arrivals, departures = passenger_moves(permutation)
    height = 296
    body = [
        panel(36, top, 635, height),
        panel(687, top, 597, height),
        label(58, top + 41, "Six passenger routes", "heading"),
        label(58, top + 69, "Route", "small"),
        label(251, top + 69, "Turnout sequence", "small"),
        label(711, top + 41, "Arrival and departure overlap", "heading"),
        label(711, top + 70, "Arrive into", "small"),
        label(1235, top + 70, "Depart from", "small", "end"),
    ]
    for index, route in enumerate((*arrivals, *departures)):
        y = top + 97 + index * 25
        body.extend(
            (
                rail(f"M 58 {y - 17} h 588", LINE, 0.8),
                label(58, y, f"{route[0]} to {route[-1]}", "label"),
                label(251, y, " / ".join(route[1:-1]), "note"),
            )
        )
    for index, arrival in enumerate(arrivals):
        y = top + 123 + index * 27
        body.append(label(711, y, arrival[-1], "label"))
        for column, departure in enumerate(departures):
            x = 934 + column * 116
            if index == 0:
                body.append(label(x, top + 96, departure[0], "label", "middle"))
            disjoint = set(arrival).isdisjoint(departure)
            if disjoint:
                body.append(
                    f'<rect x="{x - 55}" y="{y - 17}" width="110" height="22" rx="5" fill="#dcebe0"/>'
                )
            body.append(label(x, y, "Disjoint" if disjoint else "Shared", "note", "middle"))
    body.append(
        label(58, top + 266, "Reserve all listed turnouts along the selected route.", "small")
    )
    for index, note in enumerate(permutation.notes):
        body.append(label(711, top + 217 + index * 23, note, "small"))
    if any(switch.number == "DS 1:6" for switch in permutation.study.plan.switches):
        inset_top = top + height + 20
        body.append(slip_inset(inset_top, permutation.study.plan))
        height += 208
    return "".join(body), height


def slip_inset(top: int, plan: Plan) -> str:
    """Enlarge the developed slip paths without drawing construction rails."""
    geometry = slip_geometry()
    left, right = SLIP_CENTRE.x - SWITCH_HALF_SPAN, SLIP_CENTRE.x + SWITCH_HALF_SPAN

    def view(point: Point) -> tuple[float, float]:
        return 90 + (point.x - left) * 0.87, top + 115 - (point.y - SLIP_CENTRE.y) * 0.87

    parts = [
        panel(36, top, 1248, 188),
        label(58, top + 39, "Developed outside double slip", "heading"),
        label(852, top + 70, "1:6 diamond · R850 outside routes", "label"),
        label(852, top + 99, f"{geometry.switch_span_mm:.0f} mm between slip switch ports", "note"),
        label(
            852,
            top + 126,
            f"{geometry.vee_separation_mm:.1f} mm between diamond and outside vees",
            "note",
        ),
        label(852, top + 153, "One route reserves the formation.", "small"),
    ]
    for run in plan.runs:
        if all(left - 1e-8 <= point.x <= right + 1e-8 for point in run.points):
            diagonal = (run.points[0].y - SLIP_CENTRE.y) * (run.points[-1].y - SLIP_CENTRE.y) < 0
            parts.append(rail(screen_path(run.points, view), INK if diagonal else TEAL, 2.3))
    parts.extend(
        (
            dot(438, top + 115, INK, 3),
            label(74, top + 91, "A", "small", "end"),
            label(74, top + 146, "D", "small", "end"),
            label(802, top + 91, "P2/P3", "small"),
            label(802, top + 146, "P1", "small"),
            label(90, top + 164, "Ink · diamond paths", "small"),
            label(294, top + 164, "Green · outer paths", "small"),
        )
    )
    return "".join(parts)


def permutations(templates: dict[int, Template]) -> tuple[Permutation, ...]:
    return (
        single_permutation(templates),
        parcels_permutation(templates),
        slip_permutation(templates),
        freight_permutation(templates),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed assets")
    args = parser.parse_args()
    for permutation in permutations(load_templates()):
        drawing = study_svg(
            permutation.study, additional_panel=lambda top: operating_panel(top, permutation)
        )
        path = ASSETS / permutation.filename
        if args.check:
            if not path.is_file() or drawing != path.read_text(encoding="utf-8"):
                raise SystemExit(f"Regenerate {path.name} with playbook/minories_permutations.py")
        else:
            path.write_text(drawing, encoding="utf-8")
        _, extent = permutation.study.limits()
        plan = permutation.study.plan
        print(
            f"{plan.name}: {extent.width:.1f} × {extent.depth:.1f} mm, "
            f"R{plan.minimum_radius_bound():.1f}, {permutation.independent_pairs} disjoint pairs"
        )


if __name__ == "__main__":
    main()
