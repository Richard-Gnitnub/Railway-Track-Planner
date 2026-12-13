"""A synthetic fixture for exercising accepted-to-candidate planning."""

from dataclasses import replace
from math import cos, pi, sin

from .editing import FilletRequest, _fillet
from .geometry import Curve, Line, Point, Pose
from .model import (
    Connection,
    Element,
    Feature,
    Layout,
    Movement,
    Port,
    Rules,
    Spacing,
    Step,
    TrackRoute,
)
from .profiles import OO
from .storage import layout_hash


def _track(identity: str, kind: str, *curves: Curve, adjustable: bool = False) -> Element:
    start, end = curves[0].start, curves[-1].end
    a = Port(f"{identity}.a", Pose(start.point, start.heading + pi))
    b = Port(f"{identity}.b", end)
    route = TrackRoute(f"{identity}.route", a.id, b.id, curves, not adjustable)
    return Element(identity, kind, identity, adjustable, (a, b), (route,))


def layout() -> Layout:
    heading = pi / 6
    end = Pose(Point(450 + 350 * cos(heading), 100 + 350 * sin(heading)), heading)
    approach = _track("MAIN", "plain", Line(Pose(Point(15, 100), 0), 85))
    crossover = replace(
        _track("XO3", "crossover", *_fillet(Pose(Point(100, 100), 0), end, 450), adjustable=True),
        handedness="left",
    )
    platform = _track("PLATFORM-TRACK", "plain", Line(end, 250))
    siding = _track("SIDING-TRACK", "siding", Line(Pose(Point(15, 48), 0), 200))
    headshunt = _track("HEADSHUNT-TRACK", "siding", Line(Pose(Point(15, 0), 0), 200))
    features = (
        Feature(
            "ROOM",
            "room",
            "Room",
            False,
            (Point(0, -25), Point(1020, -25), Point(1020, 450), Point(0, 450)),
        ),
        Feature("SEAM-1", "seam", "Board seam", False, (Point(520, -25), Point(520, 450))),
        Feature("XO1", "reference", "XO1 datum", False, (Point(270, 100),)),
        Feature("P1", "platform", "Platform 1", False, (), "PLATFORM-TRACK.route", (18.0, 238.0)),
        Feature(
            "SIDING",
            "siding",
            "Siding clearance limits",
            False,
            (),
            "SIDING-TRACK.route",
            (8.0, 188.0),
        ),
    )
    layout = Layout(
        "r01-demo",
        "R01",
        "Synthetic nominal crossover approach and platform arrival",
        OO,
        Rules(0.002, 0.0001, 1e-8, 420.0, 20.0, 12.0),
        (approach, crossover, platform, siding, headshunt),
        (Connection("MAIN.b", "XO3.a"), Connection("PLATFORM-TRACK.a", "XO3.b")),
        features,
        (
            Movement(
                "ARRIVAL",
                "passenger arrival",
                (
                    Step("MAIN.route", True),
                    Step("XO3.route", True),
                    Step("PLATFORM-TRACK.route", True),
                ),
                "P1",
                180.0,
                True,
            ),
        ),
        (Spacing("YARD-SPACING", "SIDING-TRACK.route", "HEADSHUNT-TRACK.route", 48.0),),
    )
    return Layout.parse(layout.as_dict())


def request(baseline: Layout) -> FilletRequest:
    return FilletRequest(
        layout_hash(baseline), "R01-XO3-01", "XO3", "XO3.route", "XO1", 420.0, 660.0, 10.0
    )
