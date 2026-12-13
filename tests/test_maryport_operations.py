"""Check nominal turnout facing, lift-out states, and bounded junction diagnostics."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from railway_track_planner.cli import main
from railway_track_planner.geometry import Point
from railway_track_planner.maryport_operations import load_operations, state_report
from railway_track_planner.sampled import fixed_track
from railway_track_planner.storage import layout_hash, read_json, write_json
from railway_track_planner.validation import JunctionContact, blocking, validate

STATE = Path(__file__).resolve().parents[1] / "layouts" / "maryport" / "state.json"


@pytest.fixture(scope="module")
def operations():
    return load_operations(STATE)


def test_eight_turnouts_preserve_the_two_permitted_legs(operations):
    expected = {
        "T1": ("before", "PLATFORM-LINE.start"),
        "T2": ("after", "PLATFORM-LINE.end"),
        "XO1-DOWN": ("after", "XO1.start"),
        "XO1-UP": ("before", "XO1.end"),
        "XO2-DOWN": ("before", "XO2.start"),
        "XO2-UP": ("after", "XO2.end"),
        "XO3-UP": ("before", "XO3.start"),
        "XO3-YARD": ("after", "XO3.end"),
    }
    assert {
        item.id: (item.common_side, item.branch_port) for item in operations.turnouts
    } == expected
    links = {frozenset((link.a, link.b)) for link in operations.connections}
    for item in operations.turnouts:
        assert frozenset((item.common_port, item.normal_port)) in links
        assert frozenset((item.common_port, item.branch_port)) in links
        assert frozenset((item.normal_port, item.branch_port)) not in links


def test_xo3_yard_reports_the_siding_move_and_requires_a_reversal_for_headshunt(operations):
    path = operations.find_path("fitted", "XO3.start", "GOODS-SIDING.end")
    assert path is not None
    assert [(step.route, step.forward) for step in path.steps] == [
        ("XO3.route", True),
        ("GOODS-SIDING.route.2", True),
    ]
    assert operations.find_path("fitted", "XO3.start", "HEADSHUNT.end") is None

    departure = operations.find_path("fitted", "GOODS-SIDING.end", "HEADSHUNT.end")
    assert departure is not None
    assert [(step.route, step.forward) for step in departure.steps] == [
        ("GOODS-SIDING.route.2", False),
        ("GOODS-SIDING.route.1", False),
        ("YARD-TANGENT.route", True),
        ("HEADSHUNT.route", True),
    ]


@pytest.mark.parametrize(("rail", "length"), [("UP", 833.090437759), ("DOWN", 881.832067076)])
def test_each_insert_is_a_direct_path_only_when_fitted(operations, rail, length):
    east, west = f"NE-{rail}.east.deck", f"NE-{rail}.west.deck"
    fitted = operations.find_path("fitted", east, west)
    assert fitted is not None
    assert fitted.distance_mm == pytest.approx(length)
    assert [(step.route, step.forward) for step in fitted.steps] == [(f"NE-{rail}.insert", False)]
    assert operations.find_path("removed", east, west) is None
    assert operations.find_path("removed", east, east) is None


def test_open_door_still_flags_fitted_deck_and_both_main_lines(operations):
    before = layout_hash(operations.layout)
    fitted = state_report(operations, "fitted", door_open=True)
    assert not fitted["operable"]
    assert all(span["present"] and not span["available"] for span in fitted["lift_out_sections"])
    assert {
        (item["rule"], item["subject"])
        for item in fitted["findings"]
        if item["severity"] == "mandatory"
    } == {
        ("CLR-002", "DOWN.route"),
        ("CLR-002", "UP.route"),
        ("CLR-002", "NE-LIFT-OUT"),
    }

    closed = state_report(operations, "fitted", door_open=False)
    assert closed["operable"]
    assert all(span["present"] and span["available"] for span in closed["lift_out_sections"])
    removed = state_report(operations, "removed", door_open=True)
    assert removed["operable"]
    assert not any(span["present"] or span["available"] for span in removed["lift_out_sections"])
    assert layout_hash(operations.layout) == before


def test_known_toe_contact_does_not_hide_distant_crossings(operations):
    first = fixed_track("HOST", "plain_line", "Host", [[0, 10], [200, 10]])
    second = fixed_track("BRANCH", "plain_line", "Branch", [[20, 0], [20, 20], [180, 0]])
    layout = replace(operations.layout, elements=(first, second), connections=(), features=())
    note = JunctionContact("BRANCH.route", "HOST.route", Point(20, 10), 1)
    assert [
        (item.rule, item.subject) for item in blocking(validate(layout, junction_contacts=(note,)))
    ] == [
        ("GEO-006", "BRANCH.route/HOST.route"),
    ]


def test_operating_record_rejects_an_unmatched_geometry_hash(tmp_path):
    topology = read_json(STATE.with_name("operations-r13.json"))
    write_json(tmp_path / "operations-r13.json", topology | {"layout_sha256": "0" * 64})
    for path in (
        STATE,
        *STATE.parent.glob("revisions/*.json"),
        *STATE.parent.glob("decisions/*.json"),
    ):
        copied = tmp_path / path.relative_to(STATE.parent)
        copied.parent.mkdir(parents=True, exist_ok=True)
        copied.write_bytes(path.read_bytes())
    with pytest.raises(ValueError, match="does not match the accepted R13 geometry hash"):
        load_operations(tmp_path / "state.json")


def test_cli_reports_fitted_open_attempt_as_blocked(capsys):
    status = main(
        [
            "maryport",
            str(STATE),
            "--lift-out",
            "fitted",
            "--door",
            "open",
            "--from-port",
            "NE-UP.east.deck",
            "--to-port",
            "NE-UP.west.deck",
        ]
    )
    report = json.loads(capsys.readouterr().out)
    assert status == 1 and report["path"] is None
    assert [row["subject"] for row in report["findings"] if row["rule"] == "CLR-002"] == [
        "DOWN.route",
        "NE-LIFT-OUT",
        "UP.route",
    ]
