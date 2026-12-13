"""Operational paths over explicit track routes and port connections."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import pairwise

from .model import Connection, Layout, Movement, Step


@dataclass(frozen=True)
class Assessment:
    distance_mm: float
    usable_mm: float | None
    direction_changes: int
    problems: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            "distance_mm": self.distance_mm,
            "usable_mm": self.usable_mm,
            "direction_changes": self.direction_changes,
            "problems": list(self.problems),
        }


@dataclass(frozen=True)
class RoutePath:
    """A sequence of oriented track routes between two ports."""

    steps: tuple[Step, ...]
    distance_mm: float

    def as_dict(self) -> dict:
        return {"steps": [step.as_dict() for step in self.steps], "distance_mm": self.distance_mm}


@dataclass(frozen=True)
class Traversal:
    """A bidirectional route or section between two distinct ports."""

    id: str
    entry: str
    exit: str
    length: float


def find_path(layout: Layout, from_port: str, to_port: str) -> RoutePath | None:
    """Find the shortest route from a starting entry port to a final exit port."""
    ports = {port.id for element in layout.elements for port in element.ports}
    traversals = []
    for element in sorted(layout.elements, key=lambda item: item.id):
        local = {port.id for port in element.ports}
        traversals.extend(
            Traversal(route.id, route.entry, route.exit, route.length)
            for route in element.routes
            if route.entry in local and route.exit in local
        )
    return find_traversal_path(traversals, layout.connections, ports, from_port, to_port)


def find_traversal_path(
    traversals: Iterable[Traversal],
    connections: Iterable[Connection],
    ports: set[str],
    from_port: str,
    to_port: str,
) -> RoutePath | None:
    """Run the route search over explicitly available traversals and connections."""
    unknown = {from_port, to_port} - ports
    if unknown:
        raise ValueError(f"unknown port: {', '.join(sorted(unknown))}")
    if from_port == to_port:
        return RoutePath((), 0.0)

    # A connection joins an exited port to the next traversal's entry port.
    # Consecutive connections cannot form an undocumented turnout movement.
    type State = tuple[str, bool]
    type Edge = tuple[State, float, Step | None]
    adjacency: dict[State, list[Edge]] = defaultdict(list)
    for route in sorted(traversals, key=lambda item: item.id):
        adjacency[route.entry, False].append(
            ((route.exit, True), route.length, Step(route.id, True))
        )
        adjacency[route.exit, False].append(
            ((route.entry, True), route.length, Step(route.id, False))
        )
    for a, b in sorted((connection.a, connection.b) for connection in connections):
        if a in ports and b in ports:
            adjacency[a, True].append(((b, False), 0.0, None))
            adjacency[b, True].append(((a, False), 0.0, None))

    start, target = (from_port, False), (to_port, True)
    queue = [(0.0, start)]
    nearest = {start: 0.0}
    previous: dict[State, tuple[State, Step | None]] = {}
    while queue:
        distance, state = heappop(queue)
        if distance != nearest[state]:
            continue
        if state == target:
            steps = []
            while state != start:
                state, step = previous[state]
                if step is not None:
                    steps.append(step)
            return RoutePath(tuple(reversed(steps)), distance)
        for neighbour, length, step in adjacency[state]:
            total = distance + length
            if neighbour not in nearest or total < nearest[neighbour]:
                nearest[neighbour] = total
                previous[neighbour] = state, step
                heappush(queue, (total, neighbour))
    return None


def assess(layout: Layout, movement: Movement) -> Assessment:
    """Check explicit movement order and capacity inside clearance limits."""
    routes = {route.id: route for element in layout.elements for route in element.routes}
    features = {feature.id: feature for feature in layout.features}
    links = set(layout.connections)
    problems = []
    path = []
    distance = 0.0
    reversals = 0
    for step in movement.steps:
        route = routes.get(step.route)
        if route is None:
            problems.append(f"unknown track route {step.route}")
            continue
        entry, exit_ = (route.entry, route.exit) if step.forward else (route.exit, route.entry)
        path.append((entry, exit_, route.id))
        distance += route.length
    for (_, exit_, previous), (entry, _, next_) in pairwise(path):
        if exit_ == entry and previous == next_:
            reversals += 1
        elif Connection(*sorted((exit_, entry))) not in links:
            problems.append(f"movement jumps between {exit_} and {entry}")
    usable = None
    if movement.stop:
        stop = features.get(movement.stop)
        if stop is None or stop.route not in routes or not stop.usable_mm:
            problems.append(f"missing stopping limits for {movement.stop}")
        elif not path or path[-1][2] != stop.route:
            problems.append(f"movement does not terminate at {movement.stop}")
        else:
            usable = stop.usable_mm[1] - stop.usable_mm[0]
            if movement.train_mm > usable:
                problems.append(
                    f"{movement.train_mm:g} mm train exceeds {usable:g} mm at {stop.id}"
                )
    elif movement.train_mm:
        problems.append("a positive train length requires explicit stopping limits")
    return Assessment(distance, usable, reversals, tuple(problems))


def conflicts(layout: Layout, first: Movement, second: Movement) -> tuple[str, ...]:
    """Conservatively report shared pointwork, track and connected endpoints."""
    owners = {
        route.id: (element.id, route.entry, route.exit)
        for element in layout.elements
        for route in element.routes
    }
    first_owners = [owners[step.route] for step in first.steps if step.route in owners]
    second_owners = [owners[step.route] for step in second.steps if step.route in owners]
    common = {item[0] for item in first_owners} & {item[0] for item in second_owners}
    first_ports = {port for item in first_owners for port in item[1:]}
    second_ports = {port for item in second_owners for port in item[1:]}
    common.update(
        f"{link.a}/{link.b}"
        for link in layout.connections
        if (link.a in first_ports and link.b in second_ports)
        or (link.b in first_ports and link.a in second_ports)
    )
    return tuple(sorted(common))
