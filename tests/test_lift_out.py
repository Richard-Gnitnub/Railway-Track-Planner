"""Validate the physical Maryport lift-out and door operating states."""

from dataclasses import FrozenInstanceError, replace
from pathlib import Path

import pytest

from railway_track_planner.geometry import Point
from railway_track_planner.lift_out import door_findings, lift_out_spans
from railway_track_planner.maryport_xo3 import read_release
from railway_track_planner.sampled import fixed_feature, fixed_track
from railway_track_planner.storage import layout_hash, recover


@pytest.fixture(scope="module")
def accepted():
    root = Path(__file__).resolve().parents[1] / "layouts" / "maryport"
    archive = root / "historical-xo3" / "Maryport_R12_XO3_Site_Update.zip"
    return recover(root / "state.json"), read_release(archive).closer


def test_source_cuts_recover_increasing_chainages_without_adding_vertices(accepted):
    layout, source = accepted
    fingerprint = layout_hash(layout)
    routes = {route.id: route for element in layout.elements for route in element.routes}

    spans = lift_out_spans(layout, source)
    assert [span.route for span in spans] == ["DOWN.route", "UP.route"]
    expected = {
        "DOWN.route": (4418.368922998001, 5300.200990073814, "down_insert"),
        "UP.route": (4277.122582252769, 5110.213020012116, "up_insert"),
    }
    for span in spans:
        west, east, source_insert = expected[span.route]
        assert (span.start_mm, span.end_mm) == pytest.approx((west, east), abs=1e-8)
        route = routes[span.route]
        points = route.curves[0].points
        insert = source["ne_lift_out"][source_insert]
        assert Point(*insert[0]) not in points
        assert Point(*insert[-1]) not in points
        assert route.curves[0].pose_at(span.start_mm).point.distance_to(Point(*insert[0])) < 1e-8
        assert route.curves[0].pose_at(span.end_mm).point.distance_to(Point(*insert[-1])) < 1e-8
        with pytest.raises(FrozenInstanceError):
            setattr(span, "end_mm", 0.0)  # noqa: B010
    assert layout_hash(layout) == fingerprint


def test_recovered_open_fitted_state_blocks_both_tracks_and_deck(accepted):
    layout, source = accepted
    fingerprint = layout_hash(layout)

    findings = door_findings(layout, source, "fitted", door_open=True)

    assert [(item.rule, item.subject, item.severity) for item in findings] == [
        ("CLR-002", "DOWN.route", "mandatory"),
        ("CLR-002", "NE-LIFT-OUT", "mandatory"),
        ("CLR-002", "UP.route", "mandatory"),
    ]
    assert all(item.detail == "conflicts with NE-DOOR-SWING" for item in findings)
    assert layout_hash(layout) == fingerprint


@pytest.mark.parametrize(
    ("state", "door_open"), [("fitted", False), ("removed", False), ("removed", True)]
)
def test_recovered_safe_door_states_have_no_sweep_conflicts(accepted, state, door_open):
    layout, source = accepted

    assert door_findings(layout, source, state, door_open=door_open) == ()


def test_removed_state_still_checks_retained_tracks_and_boards(accepted):
    layout, source = accepted
    crossing = fixed_track("BLOCKED-TRACK", "line", "Blocked track", [[1500, 3280], [2600, 3280]])
    board = fixed_feature(
        "BLOCKED-BOARD",
        "baseboard",
        "Blocked fixed board",
        [[1600, 2500], [2490, 2500], [2490, 3360], [1600, 3360]],
    )
    conflicted = replace(
        layout,
        elements=(*layout.elements, crossing),
        features=(*layout.features, board),
    )

    findings = door_findings(conflicted, source, "removed", door_open=True)

    assert [(item.rule, item.subject) for item in findings] == [
        ("CLR-002", "BLOCKED-BOARD"),
        ("CLR-002", "BLOCKED-TRACK.route"),
    ]


def test_modified_source_cut_cannot_certify_an_open_attempt(accepted):
    layout, source = accepted
    lift_out = source["ne_lift_out"]
    moved_cut = [[x + 1.0, y] for x, y in lift_out["east_cut"]]
    modified = {**source, "ne_lift_out": {**lift_out, "east_cut": moved_cut}}

    with pytest.raises(ValueError, match="east: source cut does not lie"):
        door_findings(layout, modified, "removed", door_open=True)


def test_incomplete_fixed_source_path_cannot_certify_door_clearance(accepted):
    layout, source = accepted
    tracks = source["fixed_tracks"]
    fixed = tracks["inner"][0]
    modified = {**source, "fixed_tracks": {**tracks, "inner": [[*fixed[:20], *fixed[21:]]]}}

    with pytest.raises(ValueError, match="source insert and fixed vertices do not partition"):
        door_findings(layout, modified, "removed", door_open=True)


def test_unknown_state_cannot_bypass_door_validation(accepted):
    layout, source = accepted

    with pytest.raises(ValueError, match="expected fitted or removed"):
        door_findings(layout, source, "open", door_open=False)
