"""Exercise canonical geometry and independent curvature checks."""

import math
from dataclasses import FrozenInstanceError

import pytest

from railway_track_planner.geometry import (
    Arc,
    Curve,
    Line,
    Point,
    Polyline,
    Pose,
    Transition,
    angle_delta,
    numerical_curvature,
    parse_curve,
    parse_pose,
)

ORIGIN = Pose(Point(0.0, 0.0), 0.0)


def test_straight_line_sampling_and_bounds():
    line = Line(Pose(Point(2, 3), math.pi / 2), 10)

    assert line.end.x == pytest.approx(2)
    assert line.end.y == pytest.approx(13)
    assert line.curvature_at(5) == 0.0
    samples = line.sample(4)
    assert [point.x for point in samples] == pytest.approx([2, 2, 2, 2])
    assert [point.y for point in samples] == pytest.approx([3, 3 + 10 / 3, 3 + 20 / 3, 13])
    assert line.bounds() == pytest.approx((2, 3, 2, 13))


@pytest.mark.parametrize("direction", [-1.0, 1.0])
def test_quarter_turn_matches_analytic_geometry_in_both_directions(direction):
    arc = Arc(ORIGIN, math.pi * 100, direction / 200)

    assert (arc.end.x, arc.end.y) == pytest.approx((200, direction * 200))
    assert arc.end.heading == pytest.approx(direction * math.pi / 2)
    assert arc.curvature_at(20) == pytest.approx(direction / 200)
    assert arc.bounds() == pytest.approx((0, min(0, direction * 200), 200, max(0, direction * 200)))


def test_arc_bounds_include_extrema_between_endpoints():
    arc = Arc(ORIGIN, 150 * math.pi, 0.01)

    assert arc.bounds() == pytest.approx((-100, 0, 100, 200))
    assert Arc(Pose(Point(20, -30), math.pi / 2), 700, 0.01).bounds() == pytest.approx(
        (-180, -130, 20, 70),
    )


def test_transition_matches_integrated_clothoid_and_end_tangent():
    transition = Transition(ORIGIN, 100, 0.0, 0.004)

    # Reference values come from integrating the Taylor series of cos(0.2t²)
    # and sin(0.2t²) on 0 ≤ t ≤ 1, then multiplying each integral by 100 mm.
    assert (transition.end.x, transition.end.y) == pytest.approx(
        (99.600740057353405, 6.647643273119497),
        abs=1e-11,
    )
    assert transition.end.heading == pytest.approx(0.2)
    assert transition.curvature_at(0) == 0.0
    assert transition.curvature_at(50) == pytest.approx(0.002)
    assert transition.curvature_at(100) == pytest.approx(0.004)


def test_transition_bounds_contain_internal_extrema_on_both_sides_of_inflection():
    transition = Transition(Pose(Point(4, 12), -0.1), 300, 0.007, -0.008)

    left, bottom, right, top = transition.bounds()
    assert bottom < min(transition.start.y, transition.end.y)
    assert top > max(transition.start.y, transition.end.y)
    for point in transition.sample(0.5):
        assert left - 1e-10 <= point.x <= right + 1e-10
        assert bottom - 1e-10 <= point.y <= top + 1e-10


@pytest.mark.parametrize(
    "curve",
    [
        Line(ORIGIN, 50),
        Arc(Pose(Point(1_200, -2_400), 1.7), 100, -0.006),
        Arc(ORIGIN, 50, 0),
        Transition(ORIGIN, 160, -0.005, 0.009),
    ],
)
def test_numerical_curvature_matches_analytic_interior_and_endpoints(curve: Curve):
    for share in (0.0, 0.001, 0.27, 0.5, 0.73, 0.999, 1.0):
        s = curve.length * share
        assert numerical_curvature(curve, s) == pytest.approx(curve.curvature_at(s), abs=2e-8)


def test_constant_curvature_transition_and_zero_curvature_arc():
    start = Pose(Point(-30, 11), -1.2)
    line = Line(start, 100)
    assert Arc(start, 100, 0).end == line.end
    assert Transition(start, 100, 0, 0).end == line.end
    assert Transition(start, 100, 0.005, 0.005).end == Arc(start, 100, 0.005).end


def test_finite_geometry_round_trip_and_stable_types():
    curves = [
        Line(ORIGIN, 100),
        Arc(ORIGIN, 200, -0.01),
        Transition(ORIGIN, 300, 0.01, -0.002),
        Polyline((Point(2, 1), Point(3.123456789, 1), Point(3, 1.000001))),
    ]
    for curve in curves:
        assert parse_curve(curve.as_dict()) == curve
    assert parse_pose(ORIGIN.as_dict()) == ORIGIN
    assert type(parse_curve(curves[0].as_dict()).length) is float
    with pytest.raises(FrozenInstanceError):
        setattr(curves[0], "length", 10)  # noqa: B010


def test_sampled_centreline_keeps_vertices_and_distinguishes_curvature():
    points = (Point(0, 0), Point(10, 0), Point(10, 20), Point(15, 20))
    polyline = Polyline(points)

    assert polyline.start == Pose(points[0], 0)
    assert polyline.end == Pose(points[-1], 0)
    assert polyline.length == 35
    assert polyline.pose_at(15) == Pose(Point(10, 5), math.pi / 2)
    assert polyline.sample(100) == points
    samples = polyline.sample(7)
    assert [point.x for point in samples] == pytest.approx([0, 5, 10, 10, 10, 10, 15])
    assert [point.y for point in samples] == pytest.approx([0, 0, 0, 20 / 3, 40 / 3, 20, 20])
    assert tuple(samples[index] for index in (0, 2, 5, 6)) == points
    assert polyline.bounds() == (0, 0, 15, 20)
    assert polyline.sampled_curvatures() == pytest.approx((math.pi / 30, -math.pi / 25))
    assert polyline.has_analytic_curvature is False
    with pytest.raises(ValueError, match="analytic curvature is unavailable"):
        polyline.curvature_at(15)
    with pytest.raises(ValueError, match="smooth centreline"):
        numerical_curvature(polyline, 15)


def test_angle_difference_wraps_between_positive_and_negative_headings():
    assert angle_delta(-math.pi + 0.1, math.pi - 0.1) == pytest.approx(0.2)
    assert angle_delta(math.pi - 0.1, -math.pi + 0.1) == pytest.approx(-0.2)


@pytest.mark.parametrize(
    "record",
    [
        {"kind": "polyline"},
        {"kind": "line", "start": ORIGIN.as_dict(), "length": 0},
        {"kind": "line", "start": ORIGIN.as_dict(), "length": True},
        {"kind": "line", "start": ORIGIN.as_dict(), "length": math.inf},
        {"kind": "line", "start": ORIGIN.as_dict(), "length": 2, "radius": 3},
        {"kind": "arc", "start": ORIGIN.as_dict(), "length": 10, "signed_curvature": math.nan},
        {"kind": "transition", "start": ORIGIN.as_dict(), "length": 10, "end_curvature": 1},
        {"kind": "line", "start": {"x": 0, "y": 0}, "length": 20},
        {"kind": "polyline", "points": [{"x": 2, "y": 1}]},
        {"kind": "polyline", "points": [{"x": 2, "y": 1}, {"x": 2, "y": 1}]},
    ],
)
def test_reject_invalid_records(record):
    with pytest.raises(ValueError):
        parse_curve(record)


def test_curve_rejects_out_of_range_queries():
    line = Line(ORIGIN, 10)

    with pytest.raises(ValueError, match="within the curve"):
        line.pose_at(-0.001)
    with pytest.raises(ValueError, match="within the curve"):
        line.curvature_at(10.001)
    with pytest.raises(ValueError, match="max_step must be positive"):
        line.sample(0)
    with pytest.raises(ValueError, match="step must be positive"):
        numerical_curvature(line, 1, -1)
