"""Keep the offline plan and its handouts tied to the accepted R13 geometry."""

import json
import re
from itertools import pairwise
from math import dist
from pathlib import Path
from shutil import copyfile

import pytest

from railway_track_planner.storage import layout_hash, read_json, recover

ROOT = Path(__file__).resolve().parents[1]
MARYPORT = ROOT / "layouts" / "maryport"
ASSETS = ROOT / "playbook" / "assets"
PLAN = ASSETS / "maryport-r13-plan.html"
PDF = ASSETS / "maryport-r13-labelled-plan.pdf"
PREVIEW = ASSETS / "maryport-r13-overview.png"


@pytest.fixture(scope="module")
def plan():
    document = PLAN.read_text(encoding="utf-8")
    payloads = re.findall(r'<script\b[^>]*id="plan-data"[^>]*>(.*?)</script>', document, re.S)
    assert len(payloads) == 1
    return json.loads(payloads[0])


def test_plan_reproduces_all_accepted_roads_and_frame(plan):
    layout = recover(MARYPORT / "state.json")
    assert plan["revision"] == layout.revision == "R13"
    assert plan["source"] == layout_hash(layout)
    assert len(plan["roads"]) == len(layout.elements) == 9
    for element in layout.elements:
        road = plan["roads"][element.id]
        curve = element.routes[0].curves[0]
        assert road["name"] == element.label
        assert road["length"] == pytest.approx(curve.length, abs=0.001)
        assert road["points"] == [[point.x, point.y] for point in curve.points]
    room = next(feature for feature in layout.features if feature.id == "ROOM")
    assert plan["features"]["ROOM"] == [[point.x, point.y] for point in room.points]


def test_plan_marks_eight_turnout_toes_on_correct_roads(plan):
    operations = read_json(MARYPORT / "operations-r13.json")
    assert len(plan["turnouts"]) == len(operations["turnouts"]) == 8
    for record in operations["turnouts"]:
        toe = plan["turnouts"][record["id"]]
        branch, end = record["branch_port"].split(".")
        assert toe["host"] == record["host"].removesuffix(".route")
        assert toe["branch"] == branch
        assert toe["common"] == record["common_side"]
        endpoint = plan["roads"][branch]["points"][0 if end == "start" else -1]
        # Archived toe datums are rounded to five decimal places.
        assert toe["point"] == pytest.approx(endpoint, abs=0.00001)


def test_plan_radius_schedule_matches_labelled_sheets(plan):
    # Independently transcribed from the labelled R13 sheets, in model millimetres.
    crossing = {"outer": 606.5, "link": 625.6, "inner": 627.7}
    expected = {
        "up": {
            "sw-lead": 611.6,
            "sw": 735,
            "west": 5500,
            "nw": 735,
            "nw-lead": 611.6,
            "north": None,
            "ne": 725,
            "east": None,
            "se": 798.5,
            "south": None,
        },
        "down": {
            "sw-lead": 608.7,
            "sw": 790,
            "west": 5555,
            "nw": 790,
            "nw-lead": 608.7,
            "north": None,
            "ne": 750,
            "east": None,
            "se": 825,
            "south": None,
        },
        "platform": {
            "south": 790,
            "south-link": 656,
            "west": 5610,
            "north-link": 656,
            "north": 790,
        },
        "goods": {"feed": 667.8, "lead": 615, "south": 615, "west": 5380},
        "yard": {"straight": None},
        "headshunt": {"straight": None, "end": 650},
        "xo1": crossing,
        "xo2": crossing,
        "xo3": {"main": 779.4, "link": 652.2, "yard-end": 682.7},
    }
    for road_id, road in plan["roads"].items():
        prefix = road_id.split("-")[0].lower()
        radii = road["radii"]
        values = {f"{prefix}-{name}": radius for name, radius in expected[prefix].items()}
        assert len(radii) == len(values)
        assert {row["id"]: row["radius"] for row in radii} == values
        for row in radii:
            assert row["label"].strip()
            # The marker must lie on a segment of its own accepted road.
            pin = row["anchor"]
            assert any(
                abs(dist(a, pin) + dist(pin, b) - dist(a, b)) < 1e-9
                for a, b in pairwise(road["points"])
            ), row["id"]
            assert (row["kind"] == "straight") == (row["radius"] is None)
            if road_id == "XO3":
                assert row["kind"] == "estimate"


def test_straight_pins_land_inside_the_unsampled_spans(plan):
    # The long straights have only two end vertices. Snapping to one would mark a bend.
    for road_id, pins in {
        "UP": ["up-north", "up-east", "up-south"],
        "DOWN": ["down-north", "down-east", "down-south"],
        "YARD-TANGENT": ["yard-straight"],
    }.items():
        road = plan["roads"][road_id]
        anchors = {row["id"]: row["anchor"] for row in road["radii"]}
        spans = [(a, b) for a, b in pairwise(road["points"]) if dist(a, b) > 100]
        for pin, (start, end) in zip(pins, spans, strict=True):
            point = anchors[pin]
            assert point not in (start, end)
            assert dist(start, point) + dist(point, end) == pytest.approx(dist(start, end))


def test_plan_check_rejects_missing_and_damaged_outputs(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "playbook"))
    from maryport_r13_plan import check_outputs, plan_html

    expected = plan_html()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for asset in (PLAN, PDF, PREVIEW):
        assert f"]({asset.relative_to(ROOT).as_posix()})" in readme
        copyfile(asset, tmp_path / asset.name)
    check_outputs(tmp_path, expected)

    for asset in (PLAN, PDF, PREVIEW):
        output = tmp_path / asset.name
        output.unlink()
        with pytest.raises(ValueError):
            check_outputs(tmp_path, expected)
        # A swapped track label leaves valid HTML. A partial handout retains its file header.
        original = asset.read_bytes()
        damaged = original.replace(b"Down main", b"Up main") if asset == PLAN else original[:-64]
        assert damaged != original
        output.write_bytes(damaged)
        with pytest.raises(ValueError):
            check_outputs(tmp_path, expected)
        output.write_bytes(original)
