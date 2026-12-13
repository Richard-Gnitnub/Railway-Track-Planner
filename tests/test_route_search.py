"""Shortest route searches respect port phases and preserve traversal direction."""

from dataclasses import replace
from math import pi, tau

import pytest

from railway_track_planner.demo import layout as demo_layout
from railway_track_planner.geometry import Arc, Line, Point, Pose
from railway_track_planner.model import Connection, Element, Port, Step, TrackRoute
from railway_track_planner.operations import find_path


def test_find_path_preserves_direction_and_distance():
    layout = demo_layout()
    outbound = find_path(layout, "MAIN.a", "PLATFORM-TRACK.b")
    inbound = find_path(layout, "PLATFORM-TRACK.b", "MAIN.a")

    assert outbound is not None and inbound is not None
    assert outbound.steps == (
        Step("MAIN.route", True),
        Step("XO3.route", True),
        Step("PLATFORM-TRACK.route", True),
    )
    assert inbound.steps == tuple(Step(step.route, False) for step in reversed(outbound.steps))
    assert inbound.distance_mm == pytest.approx(outbound.distance_mm)
    assert outbound.distance_mm == pytest.approx(
        sum(
            route.length
            for element in layout.elements
            for route in element.routes
            if route.id in {step.route for step in outbound.steps}
        )
    )


def test_find_path_rejects_unknown_port_and_reports_unreachable():
    layout = demo_layout()

    with pytest.raises(ValueError, match="unknown port: MISSING"):
        find_path(layout, "MISSING", "MAIN.a")
    assert find_path(layout, "MAIN.a", "HEADSHUNT-TRACK.b") is None
    stationary = find_path(layout, "MAIN.a", "MAIN.a")
    assert stationary is not None and stationary.steps == () and stationary.distance_mm == 0


def test_find_path_chooses_shortest_and_breaks_equal_distance_ties_stably():
    layout = demo_layout()
    start = Pose(Point(0, 0), 0)
    line = Line(start, 500)
    loop = Arc(start, tau * 600, 1 / 600)
    routes = (
        TrackRoute("Z-Faster", "PORT-A", "PORT-B", (line,)),
        TrackRoute("A-Slower", "PORT-A", "PORT-B", (loop, Line(loop.end, 500))),
        TrackRoute("B-Faster", "PORT-A", "PORT-B", (line,)),
    )
    element = Element(
        "BYPASS",
        "crossing",
        "Bypass",
        False,
        (Port("PORT-A", Pose(start.point, pi)), Port("PORT-B", line.end)),
        routes,
    )
    layout = replace(layout, elements=(element,), connections=())

    path = find_path(layout, "PORT-A", "PORT-B")
    reordered = replace(layout, elements=(replace(element, routes=routes[::-1]),))
    assert path is not None and path.distance_mm == 500
    assert path.steps == (Step("B-Faster", True),)
    assert find_path(reordered, "PORT-A", "PORT-B") == path


def test_find_path_cannot_jump_between_turnout_branches():
    start = Pose(Point(0, 0), 0)
    through = Line(start, 500)
    diverge = Arc(start, 500, 1 / 700)
    turnout = Element(
        "JUNCTION",
        "turnout",
        "Junction",
        False,
        (
            Port("TOE", Pose(start.point, pi)),
            Port("STRAIGHT", through.end),
            Port("BRANCH", diverge.end),
        ),
        (
            TrackRoute("ST", "TOE", "STRAIGHT", (through,)),
            TrackRoute("BR", "TOE", "BRANCH", (diverge,)),
        ),
    )
    layout = replace(demo_layout(), elements=(turnout,), connections=())

    assert find_path(layout, "STRAIGHT", "BRANCH") is None
    assert find_path(layout, "BRANCH", "STRAIGHT") is None
    branch = find_path(layout, "TOE", "BRANCH")
    assert branch is not None
    assert branch.steps == (Step("BR", True),)


def test_find_path_cannot_chain_two_physical_links_without_track_traversal():
    layout = replace(
        demo_layout(),
        connections=(Connection("MAIN.b", "XO3.a"), Connection("PLATFORM-TRACK.a", "XO3.a")),
    )

    assert find_path(layout, "MAIN.a", "PLATFORM-TRACK.b") is None
