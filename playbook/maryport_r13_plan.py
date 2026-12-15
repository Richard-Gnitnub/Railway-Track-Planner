"""Generate the offline Maryport R13 plan from accepted routes and toe records."""

import argparse
import json
from itertools import pairwise
from pathlib import Path

from maryport_r13_radii import radius_schedule
from maryport_se_helix import R13_SHA256, STATE, XY, segment_distance_sq

from railway_track_planner.maryport_operations import load_operations
from railway_track_planner.storage import digest

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
TEMPLATE = HERE / "maryport_r13_plan_viewer.html"
PLAN = "maryport-r13-plan.html"
# The two sheets and their original preview were issued together against R13 at c534ad5.
ISSUED = {
    "maryport-r13-labelled-plan.pdf": "0ac3af20595970b84587d61665b3c0cbff241d51c2a6edc44777ac1b63e00e55",
    "maryport-r13-overview.png": "be98875aa56c47aa9d6690dfc7d5f3b86ec7fd00846ecb9c9dc5c93628e9d952",
}


def locate_section(points: list[XY], anchor: XY) -> XY:
    """Project the schedule pin onto the accepted centreline, including unsampled straights."""
    start, end = min(pairwise(points), key=lambda segment: segment_distance_sq(anchor, *segment))
    dx, dy = end[0] - start[0], end[1] - start[1]
    dot = (anchor[0] - start[0]) * dx + (anchor[1] - start[1]) * dy
    fraction = max(0, min(1, dot / (dx * dx + dy * dy)))
    return start[0] + fraction * dx, start[1] + fraction * dy


def plan_data() -> dict:
    model = load_operations(STATE)
    if (
        model.source_sha256 != R13_SHA256
        or digest((STATE.parent / "revisions/R13.json").read_bytes()) != R13_SHA256
    ):
        raise ValueError("The labelled plan requires the owner-accepted R13 geometry")
    schedule = radius_schedule()
    roads = {}
    for element in model.layout.elements:
        curve = element.routes[0].curves[0]
        points = [(p.x, p.y) for p in curve.points]
        rows = schedule[element.id]
        for row in rows:
            # A pin locates a portion of the road. Never derive a design radius from display chords.
            row["anchor"] = locate_section(points, row["anchor"])
        roads[element.id] = {
            "name": element.label,
            "length": curve.length,
            "points": points,
            "radii": rows,
        }
    turnouts = {
        toe.id: {
            "host": toe.host.removesuffix(".route"),
            "branch": toe.branch_port.split(".")[0],
            "point": (toe.contact.point.x, toe.contact.point.y),
            "common": toe.common_side,
            "station": toe.station_mm,
        }
        for toe in model.turnouts
    }
    identifiers = [*roads, *turnouts, *(row["id"] for rows in schedule.values() for row in rows)]
    if set(roads) != set(schedule) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Expected one schedule per road and unique plan links")
    return {
        "source": model.source_sha256,
        "revision": model.layout.revision,
        "roads": roads,
        "turnouts": turnouts,
        "features": {
            feature.id: [(point.x, point.y) for point in feature.points]
            for feature in model.layout.features
            if feature.id in {"ROOM", "FIXED-BOARD", "PLATFORM", "PLATFORM-SHELTER", "NE-LIFT-OUT"}
            or feature.id.startswith("SEAM-")
        },
    }


def plan_html() -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("@DATA@") != 1:
        raise ValueError("The R13 plan template needs one data placeholder")
    data = json.dumps(plan_data(), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return template.replace("@DATA@", data.replace("<", r"\u003c"))


def check_outputs(directory: Path, expected_html: str) -> None:
    page = directory / PLAN
    if not page.is_file() or page.read_bytes() != expected_html.encode("utf-8"):
        raise ValueError(f"Regenerate {PLAN} with playbook/maryport_r13_plan.py")
    for filename, expected_hash in ISSUED.items():
        path = directory / filename
        if not path.is_file() or digest(path.read_bytes()) != expected_hash:
            raise ValueError(f"Missing or changed R13 reference drawing: {filename}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check the viewer and issued drawings")
    args = parser.parse_args()
    html = plan_html()
    if not args.check:
        (ASSETS / PLAN).write_bytes(html.encode("utf-8"))
    check_outputs(ASSETS, html)
    print(f"PASS Maryport R13 labelled plan · {R13_SHA256}")


if __name__ == "__main__":
    main()
