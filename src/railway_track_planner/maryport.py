"""Import the verified Maryport R12 reference and R13 nominal planning geometry."""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from hashlib import sha256
from math import atan2, dist, fsum
from pathlib import Path

from .geometry import Point, angle_delta
from .model import Connection, Layout, Profile, Rules
from .sampled import fixed_feature, fixed_track, source_points

GEOMETRY_FILE = "Maryport_R12_Geometry.json"
VERIFICATION_FILE = "Maryport_R12_Verification.json"
SOURCE_DIGESTS = {
    GEOMETRY_FILE: "7db794c362545901b1f979b10460d85e18f66aba1d809f22c9527d43a0403f71",
    VERIFICATION_FILE: "4e7d26016866aaf08691b1c1d3475d28c929ad64f1d30eaa4cedc1579665dac0",
}

_TRACKS = (
    ("DOWN", "outer", "plain_line", "Down main"),
    ("UP", "inner", "plain_line", "Up main"),
    ("PLATFORM-LINE", "station", "plain_line", "Maryport platform line"),
    ("XO1", "xo1", "crossover", "Workington main-line crossover XO1"),
    ("XO2", "xo2", "crossover", "Carlisle main-line crossover XO2"),
    ("XO3", "xo3", "crossover", "Original Workington goods crossover XO3"),
    ("GOODS-SIDING", "yard", "siding", "Workington goods siding"),
    ("YARD-TANGENT", "yard_tangent_and_headshunt", "plain_line", "Goods siding straight"),
    ("HEADSHUNT", "headshunt", "siding", "Workington headshunt"),
)


class SourceError(ValueError):
    """The supplied files do not match the preserved Maryport release."""


def _verified_source(directory: Path) -> dict:
    documents = {}
    for name, expected in SOURCE_DIGESTS.items():
        raw = (directory / name).read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise SourceError(f"Maryport R12 source fingerprint changed: {name}")
        documents[name] = raw
    return json.loads(documents[GEOMETRY_FILE])


def _nearest_chainage(target: Point, points: tuple[Point, ...]) -> float:
    """Project a surveyed berth end onto the nearest source segment."""
    closest_distance = float("inf")
    closest_station = 0.0
    station = 0.0
    for start, end in zip(points, points[1:]):
        dx, dy = end.x - start.x, end.y - start.y
        length = start.distance_to(end)
        fraction = ((target.x - start.x) * dx + (target.y - start.y) * dy) / length**2
        fraction = max(0.0, min(1.0, fraction))
        error = target.distance_to(Point(start.x + fraction * dx, start.y + fraction * dy))
        if error < closest_distance:
            closest_distance = error
            closest_station = station + fraction * length
        station += length
    if closest_distance > 0.01:
        raise SourceError(f"Berth endpoint cannot be mapped within 0.01 mm: {target}")
    return closest_station


def import_r12(directory: Path) -> Layout:
    """Project the exact source vertices into fixed, read-only layout records.

    The source predates explicit pointwork route ports. Its sample curves and
    measured features support baseline comparison and drawings. Turnout route
    connections and continuous curvature remain unresolved at import.
    """
    return _project(_verified_source(directory), "R12")


def import_r13(archive: Path) -> Layout:
    """Project the exact closer-alignment member designated R13 by the owner."""
    from .maryport_xo3 import read_release

    return _project(read_release(archive).closer, "R13")


def _project(data: dict, revision: str) -> Layout:
    tracks = {key: data[key] for _, key, _, _ in _TRACKS}
    tracks["yard_tangent_and_headshunt"] = data["yard_tangent_and_headshunt"][:2]
    closer = revision == "R13"
    if closer:
        # The revised headshunt survey traces existing siding and yard-tangent
        # segments before reaching the physical headshunt. Keep each rail once.
        physical_headshunt = data["yard_tangent_and_headshunt"][1:]
        if data["headshunt"][-len(physical_headshunt) :] != physical_headshunt:
            raise SourceError("R13 survey does not preserve the physical headshunt tail")
        tracks["headshunt"] = physical_headshunt
    elements = tuple(
        fixed_track(
            identity,
            kind,
            "Workington goods crossover XO3 (nominal R13)"
            if closer and identity == "XO3"
            else label,
            tracks[key],
        )
        for identity, key, kind, label in _TRACKS
    )
    width, height = data["room_mm"]
    interfaces = tuple(
        fixed_feature(f"SEAM-{index:02}", "seam", f"Board seam {index}", row)
        for index, row in enumerate(data["seams"], 1)
    )
    lift_out = data["ne_lift_out"]
    features = (
        fixed_feature(
            "ROOM", "room", "Room", [[0, 0], [width, 0], [width, height], [0, height], [0, 0]]
        ),
        fixed_feature("FASCIA", "baseboard", "R12 fascia", data["fascia"]),
        fixed_feature(
            "FIXED-BOARD", "baseboard", "Fixed baseboard outline", data["fixed_baseboard_outline"]
        ),
        fixed_feature("PLATFORM", "platform", "Maryport platform", data["platform"]),
        fixed_feature("PLATFORM-SHELTER", "structure", "Platform shelter", data["shelter"]),
        fixed_feature("NE-LIFT-OUT", "baseboard", "North-east lift-out deck", lift_out["deck"]),
        fixed_feature("NE-LIFT-OUT-EAST", "seam", "Lift-out east face", lift_out["east_cut"]),
        fixed_feature("NE-LIFT-OUT-WEST", "seam", "Lift-out west face", lift_out["west_cut"]),
        fixed_feature("NE-DOOR-SWING", "obstacle", "Door swing", lift_out["door_swing"]),
    ) + interfaces
    platform_path = source_points(data["station"])
    berth = fixed_feature("PLATFORM-BERTH", "usable", "Platform berth", data["platform_berth"])
    berth_limits = tuple(
        sorted(
            _nearest_chainage(point, platform_path) for point in (berth.points[0], berth.points[-1])
        )
    )
    headshunt = fixed_feature(
        "HEADSHUNT-BERTH", "usable", "Headshunt usable length", data["usable_headshunt_path"]
    )
    headshunt_start = dist(tracks["headshunt"][0], data["usable_headshunt_path"][0])
    headshunt_end = headshunt_start + _length(data["usable_headshunt_path"])
    features += (
        replace(berth, route="PLATFORM-LINE.route", usable_mm=berth_limits),
        replace(headshunt, route="HEADSHUNT.route", usable_mm=(headshunt_start, headshunt_end)),
    )
    if closer:
        features += (
            fixed_feature(
                "HEADSHUNT-ROUTE-SURVEY",
                "survey",
                "Revised headshunt path survey",
                data["headshunt"],
            ),
        )
    connections = (
        Connection("DOWN.end", "DOWN.start"),
        Connection("UP.end", "UP.start"),
        Connection("GOODS-SIDING.start", "YARD-TANGENT.start"),
        Connection("HEADSHUNT.start", "YARD-TANGENT.end"),
    )
    return Layout(
        "maryport",
        revision,
        "Owner-accepted Maryport R13 nominal alignment and removable lift-out"
        if closer
        else "Historical full-room Maryport geometry and removable lift-out",
        Profile("OO", 76.2, data["gauge_mm"]),
        Rules(0.01, 0.002, 0.00001, data["curvature_pass_radius_mm"], 0.0, 2.0),
        elements,
        connections,
        features,
        (),
        (),
    )


def _length(points: list[list[float]]) -> float:
    return fsum(dist(start, end) for start, end in zip(points, points[1:]))


def _turning_extrema(path: list[list[float]], stride: int = 20) -> tuple[float, float]:
    """Estimate signed curvature over chords spanning several source vertices."""
    values = []
    for start, middle, end in zip(path, path[stride:], path[2 * stride :]):
        first = atan2(middle[1] - start[1], middle[0] - start[0])
        last = atan2(end[1] - middle[1], end[0] - middle[0])
        distance = (dist(start, middle) + dist(middle, end)) / 2
        values.append(angle_delta(last, first) / distance)
    return min(values), max(values)


def audit_r12(directory: Path) -> dict:
    """Measure the archived geometry independently of its verification report."""
    data = _verified_source(directory)
    low, high = _turning_extrema(data["xo3"])
    headshunt_length = _length(data["usable_headshunt_path"])
    platform_length = _length(data["platform_berth"])
    display_train = fsum(vehicle["length_mm"] for vehicle in data["train"])
    design_train = data["metrics"]["class37_and_three_mk3_length_mm"]
    lift_out = data["ne_lift_out"]
    checks = {
        "xo3_reversal_in_source": low < -1e-5 < 1e-5 < high,
        "xo3_toe_vertices_match": data["xo3"][0] == data["main_toe"]
        and data["xo3"][-1] == data["yard_toe"],
        "headshunt_280_mm": abs(headshunt_length - 280.0) < 0.001,
        "platform_1250_mm": abs(platform_length - 1250.0) < 0.001,
        "reference_train_fits_platform": design_train <= platform_length,
        "straight_main_centres_south_52_5_mm": abs(data["inner"][0][1] - data["outer"][0][1])
        == 52.5,
    }
    return {
        "layout": "maryport",
        "source_revision": data["revision"],
        "source_files_sha256": SOURCE_DIGESTS.copy(),
        "source_checks": checks,
        "baseline_measurements": {
            "xo3_sampled_signed_curvature_per_mm": [low, high],
            "xo3_sampled_length_mm": _length(data["xo3"]),
            "headshunt_usable_mm": headshunt_length,
            "platform_usable_mm": platform_length,
            "drawn_vehicle_body_total_mm": display_train,
            "source_reference_train_mm": design_train,
            "up_insert_sampled_mm": _length(lift_out["up_insert"]),
            "down_insert_sampled_mm": _length(lift_out["down_insert"]),
        },
    }


def main() -> int:
    """Write independent audit or canonical sampled layout to standard output."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="R12 source directory or R13 source archive")
    parser.add_argument("--layout", action="store_true", help="emit the canonical read-only layout")
    parser.add_argument(
        "--r13", action="store_true", help="project the owner-designated R13 member"
    )
    args = parser.parse_args()
    if args.r13 and not args.layout:
        parser.error("--r13 requires --layout")
    layout = (
        (import_r13(args.source) if args.r13 else import_r12(args.source)) if args.layout else None
    )
    output = layout.as_dict() if layout is not None else audit_r12(args.source)
    print(json.dumps(output, sort_keys=True, allow_nan=False))
    return int(not args.layout and not all(output["source_checks"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
