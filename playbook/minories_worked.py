"""Generate or verify the dimensioned Minories planning asset."""

from __future__ import annotations

import argparse
from collections import deque

from futers_clearances import PlatformEdge, TrackGap
from futers_studies import load_templates
from futers_study_drawing import Capacity, Study, study_svg
from illustrations import ASSETS, LINE, label, panel, rail
from minories_geometry import (
    ARRIVAL_Y,
    DEPARTURE_Y,
    STANDING_REQUIRED,
    THIRD_ROAD_Y,
    LinkCheck,
    RouteCheck,
    minories,
    route_checks,
    throat_links,
)

# Directed links for travel towards the platforms. For a departure, reverse the links.
# Each crossover joins its two toes by one link. A move via either end uses its turnout.
TOWARDS_PLATFORMS = (
    ("A", "XD2"),
    ("XD2", "XA1"),
    ("XA1", "T"),
    ("T", "P2"),
    ("T", "P3"),
    ("D", "XD1"),
    ("XD1", "XD2"),
    ("XD1", "XA2"),
    ("XA1", "XA2"),
    ("XA2", "P1"),
)
PLATFORMS = ("P1", "P2", "P3")


def shortest_route(start: str, stop: str, links: tuple[tuple[str, str], ...]) -> tuple[str, ...]:
    queue = deque([(start,)])
    visited = {start}
    while queue:
        route = queue.popleft()
        if route[-1] == stop:
            return route
        for entrance, exit_port in links:
            if entrance == route[-1] and exit_port not in visited:
                visited.add(exit_port)
                queue.append((*route, exit_port))
    return ()


def passenger_routes(
    links: tuple[tuple[str, str], ...] = TOWARDS_PLATFORMS,
) -> dict[str, tuple[str, ...]]:
    departures = tuple((stop, start) for start, stop in links)
    return {
        **{f"A to {stop}": shortest_route("A", stop, links) for stop in PLATFORMS},
        **{f"{start} to D": shortest_route(start, "D", departures) for start in PLATFORMS},
    }


def compatible_pairs(routes: dict[str, tuple[str, ...]]) -> set[tuple[str, str]]:
    return {
        (arrival, departure)
        for arrival in PLATFORMS
        for departure in PLATFORMS
        if set(routes[f"A to {arrival}"]).isdisjoint(routes[f"{departure} to D"])
    }


def verify_movements(results: tuple[RouteCheck, ...], switches: set[str]) -> set[tuple[str, str]]:
    routes = passenger_routes()
    if set(routes) != {check.movement for check in results}:
        raise ValueError("The curvature checks do not cover all six passenger routes")
    for check in results:
        path = routes[check.movement]
        if not path or not set(path[1:-1]) <= switches:
            raise ValueError(f"{check.movement}: required movement is missing")
        if path[1:-1] != check.resources:
            raise ValueError(f"{check.movement}: curvature route and turnout graph differ")
    compatible = compatible_pairs(routes)
    if compatible != {("P2", "P1"), ("P3", "P1")}:
        raise ValueError("Expected independent through-road pairs are missing")
    broken = passenger_routes(tuple(edge for edge in TOWARDS_PLATFORMS if edge != ("XA1", "XA2")))
    if broken["A to P1"] or any(not route for key, route in broken.items() if key != "A to P1"):
        raise ValueError("Removing XA must isolate only the arrival into P1")
    return compatible


def route_panel(
    top: int,
    results: tuple[RouteCheck, ...],
    compatible: set[tuple[str, str]],
    crossover: LinkCheck,
) -> tuple[str, int]:
    height = 318
    body = [
        panel(36, top, 635, height),
        panel(687, top, 597, height),
        label(58, top + 41, "Curvature by movement", "heading"),
        label(58, top + 66, "Changes of bend direction along each route", "note"),
        label(268, top + 96, "Diverging moves", "small"),
        label(537, top + 96, "Developed", "small", "end"),
        label(647, top + 96, "Scenic curve", "small", "end"),
        label(711, top + 41, "Arrival and departure overlap", "heading"),
        label(711, top + 66, "Shared routes use a common berth or turnout.", "note"),
        label(711, top + 104, "Arrive into", "small"),
        label(1181, top + 104, "Depart from", "small", "end"),
    ]
    for index, result in enumerate(results):
        y = top + 121 + index * 26
        body.extend(
            (
                rail(f"M 58 {y - 17} h 588", LINE, 0.8),
                label(58, y, result.movement, "label"),
                label(268, y, ", ".join(result.via) or "Normal", "note"),
                label(537, y, str(result.developed_changes), "label", "end"),
                label(647, y, str(result.rolled_changes), "label", "end"),
            )
        )
    for index, arrival in enumerate(PLATFORMS):
        y = top + 165 + index * 35
        body.append(label(711, y, arrival, "label"))
        for column, departure in enumerate(PLATFORMS):
            x = 940 + column * 114
            if index == 0:
                body.append(label(x, top + 130, departure, "label", "middle"))
            independent = (arrival, departure) in compatible
            if independent:
                body.append(
                    f'<rect x="{x - 52}" y="{y - 18}" width="104" height="24" rx="5" fill="#dcebe0"/>'
                )
            body.append(label(x, y, "Disjoint" if independent else "Shared", "note", "middle"))
    body.extend(
        (
            label(
                58,
                top + 292,
                f"{crossover.developed_between_bends_mm:.1f} mm crossover tangent rolls to "
                f"{crossover.rolled_between_bends_mm:.1f} mm of gentle curve.",
                "small",
            ),
            label(
                711,
                top + 292,
                "Disjoint routes still need stock sweep and interlocking checks.",
                "small",
            ),
        )
    )
    return "".join(body), height


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed asset")
    args = parser.parse_args()
    templates = load_templates()
    plan = minories(templates)
    results = route_checks(templates)
    compatible = verify_movements(results, {switch.id for switch in plan.switches})
    side_platform, island = plan.strips
    crossover = throat_links(templates)[0]
    study = Study(
        plan,
        (
            TrackGap("A / D, twin approach", 65, DEPARTURE_Y, ARRIVAL_Y),
            TrackGap("P1 / P2, beyond the throat", 2660, DEPARTURE_Y, ARRIVAL_Y),
            TrackGap("P2 / P3 across the island", 2760, ARRIVAL_Y, THIRD_ROAD_Y),
        ),
        (
            PlatformEdge("P1 side platform edge", DEPARTURE_Y, side_platform.y1),
            PlatformEdge("P2 island edge", ARRIVAL_Y, island.y0),
            PlatformEdge("P3 island edge", THIRD_ROAD_Y, island.y1),
        ),
        tuple(
            Capacity(
                f"{stage.name} stage",
                stage.length,
                STANDING_REQUIRED,
            )
            for stage in plan.stages
        ),
    )
    drawing = study_svg(
        study, additional_panel=lambda top: route_panel(top, results, compatible, crossover)
    )
    path = ASSETS / "minories-worked.svg"
    if args.check:
        if not path.is_file() or drawing != path.read_text(encoding="utf-8"):
            raise SystemExit(f"Regenerate {path.name} with playbook/minories_worked.py")
    else:
        path.write_text(drawing, encoding="utf-8")
    _, extent = study.limits()
    print(
        f"{plan.name}: {extent.width:.1f} × {extent.depth:.1f} mm, "
        f"running-radius floor {plan.minimum_radius_bound():.1f} mm"
    )
    for check in results:
        print(
            f"  {check.movement}: {check.developed_changes} developed, {check.rolled_changes} rolled"
        )


if __name__ == "__main__":
    main()
