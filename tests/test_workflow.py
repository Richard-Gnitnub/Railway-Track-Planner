"""Prove disposable mutations cannot pass the baseline and validation checks."""

from dataclasses import fields, replace
from math import pi
from pathlib import Path
from xml.etree import ElementTree

import pytest

from railway_track_planner.editing import compare, propose
from railway_track_planner.geometry import Arc, Curve, Line, Point, Pose, Transition
from railway_track_planner.model import (
    Connection,
    Element,
    Feature,
    Layout,
    Movement,
    Port,
    Profile,
    Rules,
    Spacing,
    Step,
    TrackRoute,
)
from railway_track_planner.operations import assess, conflicts
from railway_track_planner.storage import canonical, layout_hash, read_layout, recover, write_json
from railway_track_planner.validation import blocking, curvature_reverses, validate


def _element(identity: str, curves: tuple[Curve, ...], *, kind: str = "line") -> Element:
    entry = f"{identity}.entry"
    exit_ = f"{identity}.exit"
    start, end = curves[0].start, curves[-1].end
    return Element(
        id=identity,
        kind=kind,
        label=identity,
        adjustable=False,
        ports=(Port(entry, Pose(start.point, start.heading + pi)), Port(exit_, end)),
        routes=(TrackRoute(f"{identity}.route", entry, exit_, curves, allow_reverse=False),),
        handedness="left" if kind == "turnout" else "",
        toe=entry if kind == "turnout" else "",
    )


def _line(identity: str, x: float, y: float, length: float) -> Element:
    return _element(identity, (Line(Pose(Point(x, y), 0), length),))


@pytest.fixture
def layout() -> Layout:
    """Synthetic geometry keeps fault checks independent of imported designs."""
    throat = _element("T1", (Line(Pose(Point(0, 0), 0), 200),), kind="turnout")
    return Layout(
        id="regression-fixture",
        revision="r01",
        intent="Protect nominated geometry and demonstrate independent movement checks.",
        profile=Profile("OO-example", 76.2, 16.5),
        rules=Rules(0.01, 0.001, 1e-6, 500.0, 15.0, 10.0),
        elements=(
            throat,
            _line("MAIN", 200, 0, 400),
            _line("ADJACENT", 200, 52.5, 400),
            _line("SIDING", 200, 125, 120),
        ),
        connections=(Connection("MAIN.entry", "T1.exit"),),
        features=(
            Feature(
                "ROOM",
                "room",
                "Room",
                False,
                (Point(-20, -30), Point(660, -30), Point(660, 150), Point(-20, 150)),
            ),
            Feature("SEAM", "seam", "Board seam", False, (Point(385, -30), Point(385, 150))),
            Feature("P1", "platform", "Platform 1", False, (), "MAIN.route", (30.0, 360.0)),
        ),
        movements=(
            Movement(
                "arrival",
                "arrival",
                (Step("T1.route", True), Step("MAIN.route", True)),
                "P1",
                300.0,
                True,
            ),
        ),
        spacing=(Spacing("straight-centres", "MAIN.route", "ADJACENT.route", 52.5),),
    )


def _set_element(layout: Layout, element: Element) -> Layout:
    return replace(
        layout,
        revision="r02",
        elements=tuple(
            element if current.id == element.id else current for current in layout.elements
        ),
    )


def _set_feature(layout: Layout, feature: Feature) -> Layout:
    return replace(
        layout,
        revision="r02",
        features=tuple(
            feature if current.id == feature.id else current for current in layout.features
        ),
    )


def _codes(candidate: Layout) -> set[tuple[str, str]]:
    return {(finding.rule, finding.subject) for finding in blocking(validate(candidate))}


def _acceptance_records(root: Path, layout: Layout) -> Path:
    state = root / "project-state.json"
    write_json(root / "revisions" / "accepted.json", layout.as_dict())
    write_json(
        root / "decisions" / "fixture.json",
        {
            "layout_id": layout.id,
            "revision": layout.revision,
            "sha256": layout_hash(layout),
            "decision": "accept",
            "authority": "Synthetic regression fixture",
            "evidence": "Acceptance configured by the test.",
        },
    )
    write_json(
        state,
        {
            "schema": 1,
            "layout_id": layout.id,
            "accepted": "revisions/accepted.json",
            "acceptance": "decisions/fixture.json",
        },
    )
    return state


def test_controlled_candidate_improves_and_reopens_without_promoting(tmp_path):
    from railway_track_planner import demo

    baseline = demo.layout()
    accepted_hash = layout_hash(baseline)
    state = _acceptance_records(tmp_path, baseline)
    request = demo.request(baseline)

    candidate, report = propose(recover(state), request)
    assert candidate is not None
    assert report["status"] == "candidate"
    assert report["changed"] == [request.element]
    assert report["candidate_separation_mm"] < report["original_separation_mm"]
    assert report["alternatives_examined"] > 1
    assert report["baseline_sha256"] == accepted_hash
    assert report["candidate_sha256"] == layout_hash(candidate)
    assert compare(baseline, candidate, {request.element}).violations == ()
    assert blocking(validate(candidate)) == ()
    assert layout_hash(recover(state)) == accepted_hash

    candidate_path = tmp_path / "candidates" / "working.json"
    write_json(candidate_path, candidate.as_dict())
    reopened = read_layout(candidate_path)
    repeated, repeated_report = propose(recover(state), request)
    assert layout_hash(reopened) == layout_hash(repeated)
    assert repeated_report == report
    candidate_path.unlink()
    assert layout_hash(recover(state)) == accepted_hash


def test_stale_request_and_wrong_scope_fail_before_editing():
    from railway_track_planner import demo

    baseline = demo.layout()
    request = demo.request(baseline)

    with pytest.raises(ValueError, match="pin the accepted baseline"):
        propose(baseline, replace(request, baseline_sha256="0" * 64))
    with pytest.raises(ValueError, match="one adjustable element"):
        propose(baseline, replace(request, element="missing"))


def test_impossible_local_refit_retains_accepted_revision():
    from railway_track_planner import demo

    baseline = demo.layout()
    request = replace(
        demo.request(baseline),
        min_radius_mm=1_000_000_000,
        max_radius_mm=1_000_000_000,
    )

    candidate, report = propose(baseline, request)

    assert candidate is None
    assert report["status"] == "baseline retained"
    assert report["candidate_sha256"] is None
    assert report["rejected_by"]
    assert layout_hash(baseline) == request.baseline_sha256


def test_unrelated_turnout_move_detected_even_if_added_to_scope(layout):
    turnout = layout.elements[0]
    moved = replace(
        _element(turnout.id, (Line(Pose(Point(2, 0), 0), 200),), kind="turnout"),
        adjustable=turnout.adjustable,
    )
    candidate = _set_element(layout, moved)

    assert not blocking(validate(layout))
    assert ("GEO-001", "MAIN.entry/T1.exit") in _codes(candidate)
    assert "unauthorised change: T1" in compare(layout, candidate, set()).violations
    assert "locked record in declared scope: T1" in compare(layout, candidate, {"T1"}).violations


def test_disappearing_or_regenerated_siding_fails_identity_regression(layout):
    siding = next(item for item in layout.elements if item.id == "SIDING")
    without = replace(
        layout,
        revision="r02",
        elements=tuple(item for item in layout.elements if item.id != "SIDING"),
    )
    regenerated = replace(without, elements=(*without.elements, replace(siding, id="SIDING-NEW")))

    assert compare(layout, without, set()).violations == ("identity added or removed: SIDING",)
    assert set(compare(layout, regenerated, {"SIDING"}).violations) == {
        "identity added or removed: SIDING",
        "identity added or removed: SIDING-NEW",
    }


def test_duplicate_canonical_id_is_rejected(layout):
    record = layout.as_dict()
    record["elements"].append(record["elements"][0])

    with pytest.raises(ValueError, match="duplicate record identity"):
        Layout.parse(record)


def test_turnout_handedness_detected_independently_of_boundary_geometry(layout):
    turnout = layout.elements[0]
    candidate = _set_element(layout, replace(turnout, handedness="right"))
    report = compare(layout, candidate, {turnout.id})

    assert "T1: protected handedness changed" in report.violations
    assert candidate.elements[0].routes == turnout.routes
    assert candidate.elements[0].ports == turnout.ports


def test_reduced_track_centres_and_changed_spacing_rules_are_detected(layout):
    reduced = _set_element(layout, _line("ADJACENT", 200, 48, 400))
    changed_rule = replace(reduced, spacing=(replace(layout.spacing[0], minimum_mm=47.0),))

    assert ("CLR-001", "straight-centres") in _codes(reduced)
    assert (
        "protected layout field changed: spacing" in compare(layout, changed_rule, set()).violations
    )


def test_reverse_curvature_uses_signed_traversal_and_straight_relief(layout):
    left = Arc(Pose(Point(0, 0), 0), 60, 1 / 550)
    right = Arc(left.end, 60, -1 / 550)
    candidate = replace(
        layout,
        elements=(_element("CURVE", (left, right)),),
        connections=(),
        spacing=(),
        features=(),
        movements=(),
    )

    assert ("GEO-005", "CURVE.route") in _codes(candidate)
    assert curvature_reverses(((right, False), (left, False)), 1e-6, 15)
    assert not curvature_reverses(((left, True), (left, True)), 1e-6, 15)
    relief = Line(left.end, 20)
    eased_right = Arc(relief.end, 60, -1 / 550)
    assert not curvature_reverses(((left, True), (relief, True), (eased_right, True)), 1e-6, 15)
    noisy = Arc(left.end, 20, -1e-8)
    assert not curvature_reverses(((left, True), (noisy, True)), 1e-6, 15)
    internal_reverse = Transition(left.start, 100, 1 / 600, -1 / 800)
    assert curvature_reverses(((internal_reverse, True),), 1e-6, 15)


def test_radius_below_layout_limit_is_detected(layout):
    too_tight = _element("CURVE", (Arc(Pose(Point(0, 0), 0), 150, 1 / 400),))
    candidate = replace(
        layout, elements=(too_tight,), connections=(), spacing=(), features=(), movements=()
    )

    assert ("GEO-004", "CURVE.route") in _codes(candidate)


def test_removed_connection_breaks_required_movement(layout):
    candidate = replace(layout, connections=())

    assert ("OPS-002", "arrival") in _codes(candidate)
    assert any(
        "movement jumps" in message for message in assess(candidate, layout.movements[0]).problems
    )
    assert (
        "protected layout field changed: connections"
        in compare(layout, candidate, set()).violations
    )


def test_shortened_platform_rejects_a_train_that_used_to_fit(layout):
    platform = next(item for item in layout.features if item.id == "P1")
    candidate = _set_feature(layout, replace(platform, usable_mm=(30.0, 290.0)))

    assert assess(layout, layout.movements[0]).usable_mm == 330
    assert assess(candidate, candidate.movements[0]).usable_mm == 260
    assert ("OPS-002", "arrival") in _codes(candidate)
    assert "unauthorised change: P1" in compare(layout, candidate, set()).violations


def test_moved_baseboard_seam_changes_protected_feature(layout):
    seam = next(item for item in layout.features if item.id == "SEAM")
    candidate = _set_feature(layout, replace(seam, points=(Point(400, -30), Point(400, 150))))

    assert "unauthorised change: SEAM" in compare(layout, candidate, set()).violations


def test_conflicts_report_shared_track_and_connections(layout):
    arrival = layout.movements[0]
    opposing = Movement(
        "departure", "departure", (Step("MAIN.route", False), Step("T1.route", False)), "", 0, False
    )
    independent = Movement("shunt", "shunt", (Step("SIDING.route", True),), "", 0, False)

    assert not assess(layout, opposing).problems
    assert conflicts(layout, arrival, opposing) == ("MAIN", "MAIN.entry/T1.exit", "T1")
    assert conflicts(layout, arrival, independent) == ()


def test_layout_constraints_and_profiles_cannot_leak_between_projects(layout, tmp_path):
    maryport_fixture = replace(layout, id="maryport-fixture")
    barrow_fixture = replace(
        layout,
        id="barrow-fixture",
        profile=Profile("EM-example", 76.2, 18),
        rules=replace(layout.rules, min_radius_mm=600.0),
        spacing=(replace(layout.spacing[0], minimum_mm=47.75),),
    )
    maryport = _acceptance_records(tmp_path / "maryport", maryport_fixture)
    barrow = _acceptance_records(tmp_path / "barrow", barrow_fixture)
    leaked = replace(barrow_fixture, rules=maryport_fixture.rules, spacing=maryport_fixture.spacing)

    assert recover(maryport).spacing[0].minimum_mm == 52.5
    assert recover(barrow).spacing[0].minimum_mm == 47.75
    assert recover(barrow).profile.gauge_mm == 18
    assert compare(maryport_fixture, barrow_fixture, set()).violations == (
        "candidate belongs to another layout",
    )
    assert set(compare(barrow_fixture, leaked, set()).violations) == {
        "protected layout field changed: rules",
        "protected layout field changed: spacing",
    }


@pytest.mark.parametrize("rule", ["endpoint_mm", "tangent_rad", "curvature_per_mm"])
def test_weakened_tolerance_is_caught_even_without_geometry_changes(layout, rule):
    known_rules = {item.name for item in fields(layout.rules)}
    assert rule in known_rules
    weakened = replace(layout.rules, **{rule: 10 * getattr(layout.rules, rule)})
    candidate = replace(layout, rules=weakened)

    assert not blocking(validate(candidate))
    assert compare(layout, candidate, set()).violations == (
        "protected layout field changed: rules",
    )


def test_unapproved_candidate_cannot_replace_accepted_baseline(layout, tmp_path):
    state = _acceptance_records(tmp_path, layout)
    candidate = replace(layout, revision="r02")
    write_json(tmp_path / "revisions" / "candidate.json", candidate.as_dict())
    old_state = state.read_bytes()
    write_json(
        state,
        {
            "schema": 1,
            "layout_id": layout.id,
            "accepted": "revisions/candidate.json",
            "acceptance": "decisions/fixture.json",
        },
    )

    with pytest.raises(ValueError, match="recorded acceptance disagree"):
        recover(state)
    state.write_bytes(old_state)
    assert layout_hash(recover(state)) == layout_hash(layout)


def test_canonical_hash_ignores_record_order_and_json_format(layout, tmp_path):
    record = layout.as_dict()
    record["elements"].reverse()
    record["features"].reverse()
    source = tmp_path / "reordered.json"
    source.write_text(canonical(record).decode().replace("  ", "    "), encoding="utf-8")

    assert layout_hash(read_layout(source)) == layout_hash(layout)


@pytest.mark.parametrize("extension", ["svg", "png"])
def test_missing_stale_and_truncated_exports_are_rejected(layout, tmp_path, extension):
    from railway_track_planner import export

    image = tmp_path / f"preview.{extension}"

    assert not export.verify(layout, image)
    export.write(layout, image)
    assert export.verify(layout, image)
    updated = replace(layout, revision="r02")
    assert not export.verify(updated, image)
    artifact = image.read_bytes()
    image.write_bytes(artifact[: len(artifact) // 2])
    assert not export.verify(layout, image)


def test_svg_positions_identity_and_scale_match_source_geometry(layout, tmp_path):
    from railway_track_planner import export

    image = tmp_path / "preview.svg"
    export.write(layout, image)
    root = ElementTree.parse(image).getroot()
    track = root.find("{*}g[@data-layer='track']")
    assert track is not None
    assert {path.attrib["data-id"] for path in track.findall("{*}polyline")} == {
        element.id for element in layout.elements
    }
    adjacent = track.find("{*}polyline[@data-id='ADJACENT']")
    assert adjacent is not None
    coordinates = adjacent.attrib["points"].split()
    assert coordinates[0] == "200.000000,-52.500000"
    assert coordinates[-1] == "600.000000,-52.500000"
    assert root.attrib["width"] == "724.000000mm"
    assert root.attrib["height"] == "224.000000mm"
    assert root.attrib["data-source-sha256"] == layout_hash(layout)

    track.remove(adjacent)
    ElementTree.ElementTree(root).write(image, encoding="utf-8", default_namespace=None)
    assert not export.verify(layout, image)


def test_comparison_pairs_use_matching_frames_and_show_distinct_revisions(tmp_path):
    from railway_track_planner import demo, export

    baseline = demo.layout()
    request = demo.request(baseline)
    candidate, _ = propose(baseline, request)
    assert candidate is not None
    export.comparison(baseline, candidate, tmp_path, frozenset({request.element}))

    widths = {}
    for extent in ("full", "local"):
        before = ElementTree.parse(tmp_path / f"{extent}-before.svg").getroot()
        after = ElementTree.parse(tmp_path / f"{extent}-candidate.svg").getroot()
        assert before.attrib["viewBox"] == after.attrib["viewBox"]
        assert before.attrib["data-revision"] == baseline.revision
        assert after.attrib["data-revision"] == candidate.revision
        assert before.attrib["data-source-sha256"] != after.attrib["data-source-sha256"]
        assert (tmp_path / f"{extent}-comparison.html").is_file()
        assert (tmp_path / f"{extent}-before.png").is_file()
        assert (tmp_path / f"{extent}-candidate.png").is_file()
        widths[extent] = float(before.attrib["width"].removesuffix("mm"))
    assert widths["local"] < widths["full"]


def test_incidental_crossing_at_spatial_cell_edge_is_detected(layout):
    branch = _element("CROSSING", (Line(Pose(Point(250, -20), pi / 2), 100),))
    candidate = replace(layout, elements=(*layout.elements, branch))
    findings = _codes(candidate)
    assert ("GEO-006", "CROSSING.route/MAIN.route") in findings
    assert ("GEO-006", "ADJACENT.route/CROSSING.route") in findings
    assert ("GEO-006", "MAIN.route/T1.route") not in findings
