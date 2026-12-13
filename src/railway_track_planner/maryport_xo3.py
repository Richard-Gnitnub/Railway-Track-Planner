"""Verify and replay the historical Maryport XO3 alignment archive."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from bisect import bisect_right
from dataclasses import dataclass
from io import BytesIO
from math import ceil, hypot, isclose
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .geometry import Point, Polyline
from .storage import canonical, digest, write_bytes

ARCHIVE_NAME = "Maryport_R12_XO3_Site_Update.zip"
ARCHIVE_SHA256 = "e3da7e6596061200170d8a5077188a2ecd6c94664d6c55fc49f242c823bfb189"
PACK_NAME = "Maryport_R12_XO3_Closer_Alignment_Pack.zip"
PACK_SHA256 = "8316da4a5976b9af0be55a5bef49cf76de0f3cc2008e2869073cedb12d394c56"
BASELINE = "inputs/Maryport_R12_Geometry.json"
HANDEDNESS = "inputs/Maryport_R12_XO3_Handedness_Candidate.json"
CLOSER = "Maryport_R12_XO3_Closer_Alignment.json"
REPORT = "XO3_Alignment_Verification.json"
REBUILD = "rebuild_xo3.py"
SOURCE_HASHES = {
    BASELINE: "7db794c362545901b1f979b10460d85e18f66aba1d809f22c9527d43a0403f71",
    HANDEDNESS: "e0cb4da24d9f92febc200517a0aef1403d1decad6cd81fbd4d01019ccb6dd296",
    CLOSER: "0ed68f0a7b67b9c3ce41b051d12b2e7370d41ba569e63efe3b6b4451189b5840",
    REPORT: "757abcb17099954d75746a22e7658bfd51628a91cf4e21351fa6a80f2e3e2e96",
}

_SHARED_CHANGES = {
    "revision",
    "based_on_revision",
    "main_toe",
    "yard_toe",
    "xo3",
    "xo3_native",
    "xo3_handedness_candidate",
    "metrics.fascia_margins_mm.xo3",
    "xo3_display.main_toe",
    "xo3_display.yard_toe",
    "xo3_display.xo3",
}
_CLOSER_ONLY = {
    "headshunt",
    "xo3_display.headshunt",
    "xo3_alignment",
    "metrics.existing_xo3_reverse_curve",
}


@dataclass(frozen=True)
class Xo3Release:
    baseline: dict
    handedness: dict
    closer: dict
    reference_report: dict
    archive_sha256: str
    closer_sha256: str


def _pack_bytes(archive: Path) -> bytes:
    data = archive.read_bytes()
    if digest(data) != ARCHIVE_SHA256:
        raise ValueError("Maryport XO3 outer archive hash differs from the accepted source")
    with ZipFile(BytesIO(data)) as outer:
        manifest = json.loads(outer.read("SHA256_MANIFEST.json"))
        if set(outer.namelist()) - {"SHA256_MANIFEST.json"} != manifest.keys():
            raise ValueError("Maryport XO3 manifest and archive members disagree")
        for name, expected in manifest.items():
            member = outer.read(name)
            if len(member) != expected["bytes"] or digest(member) != expected["sha256"]:
                raise ValueError(f"Maryport XO3 manifest mismatch: {name}")
        pack = outer.read(PACK_NAME)
        if digest(pack) != PACK_SHA256:
            raise ValueError("Maryport XO3 nested pack hash differs")
        with ZipFile(BytesIO(pack)) as inner:
            for name in manifest.keys() & set(inner.namelist()):
                if inner.read(name) != outer.read(name):
                    raise ValueError(f"Maryport XO3 duplicate member disagrees: {name}")
    return pack


def read_release(archive: Path) -> Xo3Release:
    """Read the exact source bytes pinned by the owner decision and historical report."""
    with ZipFile(BytesIO(_pack_bytes(archive))) as inner:
        records = {}
        for name, expected in SOURCE_HASHES.items():
            raw = inner.read(name)
            if digest(raw) != expected:
                raise ValueError(f"Maryport XO3 source fingerprint differs: {name}")
            records[name] = json.loads(raw)
    return Xo3Release(
        records[BASELINE],
        records[HANDEDNESS],
        records[CLOSER],
        records[REPORT],
        ARCHIVE_SHA256,
        SOURCE_HASHES[CLOSER],
    )


def _changes(before: dict, after: dict, prefix: str = "") -> set[str]:
    changes = set()
    for key in before.keys() | after.keys():
        left, right = before.get(key), after.get(key)
        if key in before and key in after and left == right:
            continue
        name = prefix + key
        if isinstance(left, dict) and isinstance(right, dict) and name != "xo3_native":
            changes.update(_changes(left, right, name + "."))
        else:
            changes.add(name)
    return changes


def _sampled_curvature(points: list, *, span: float = 6.0) -> tuple[float, float]:
    vertices = tuple(Point(*point) for point in points)
    path = Polyline(
        tuple(
            vertex
            for index, vertex in enumerate(vertices)
            if not index or vertex.distance_to(vertices[index - 1]) > 1e-8
        )
    )
    stations = range(ceil((path.length - 2 * span) * 2))
    values = []
    for index in stations:
        distance = span + index / 2
        a, b, c = (path.pose_at(distance + offset).point for offset in (-span, 0, span))
        cross = (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x)
        values.append(2 * cross / (a.distance_to(b) * b.distance_to(c) * a.distance_to(c)))
    return min(values), max(values)


def _analytic_audit(records: list, centreline: list) -> dict:
    """Check every stored cubic interval and its published sample vertices."""
    knots = []
    coefficients = []
    largest_q = 0.0
    largest_curvature = 0.0
    previous_end = None
    for segment in records:
        nodes = segment["x_nodes_mm"]
        derivatives = segment["second_derivative_per_mm"]
        columns = list(zip(*segment["polynomial_coefficients"], strict=True))
        if len(columns) != len(nodes) - 1 or len(derivatives) != len(nodes):
            raise ValueError("invalid interval data")
        if knots and nodes[0] != knots[-1]:
            raise ValueError("nominal alignment contains a chainage gap")
        knots.extend(nodes if not knots else nodes[1:])
        coefficients.extend(columns)
        samples = ceil((nodes[-1] - nodes[0]) * 20)
        for index in range(samples + 1):
            x = nodes[0] + (nodes[-1] - nodes[0]) * index / samples
            interval = min(bisect_right(nodes, x) - 1, len(columns) - 1)
            _, slope, second = _evaluate(columns[interval], x - nodes[interval])
            largest_curvature = max(largest_curvature, second / hypot(1, slope) ** 3)
        for index, coefficients_for_interval in enumerate(columns):
            length = nodes[index + 1] - nodes[index]
            if length <= 0:
                raise ValueError("nominal alignment has a nonpositive interval")
            start = _evaluate(coefficients_for_interval, 0)
            end = _evaluate(coefficients_for_interval, length)
            if (
                previous_end
                and max(abs(a - b) for a, b in zip(start, previous_end, strict=True)) > 1e-8
            ):
                raise ValueError("nominal alignment is discontinuous at a cubic join")
            for value, reference in (
                (start[2], derivatives[index]),
                (end[2], derivatives[index + 1]),
            ):
                if value < -1e-12 or abs(value - reference) > 1e-12:
                    raise ValueError("invalid signed second derivative in XO3")
                largest_q = max(largest_q, value)
            previous_end = end

    vertex_error = 0.0
    for x, y in centreline:
        if not knots[0] <= x <= knots[-1]:
            raise ValueError("XO3 vertex lies beyond its analytical alignment")
        index = min(bisect_right(knots, x) - 1, len(coefficients) - 1)
        nominal_y, _, _ = _evaluate(coefficients[index], x - knots[index])
        vertex_error = max(vertex_error, abs(nominal_y - y))
    if vertex_error > 1e-8:
        raise ValueError("stored XO3 vertices disagree with analytical alignment")
    return {
        "intervals_checked": len(coefficients),
        "vertices_checked": len(centreline),
        "no_reverse_curvature": True,
        "sampled_minimum_radius_mm": 1 / largest_curvature,
        "continuous_radius_lower_bound_mm": 1 / largest_q,
    }


def _evaluate(coefficients: tuple, x: float) -> tuple[float, float, float]:
    a, b, c, d = coefficients
    return ((a * x + b) * x + c) * x + d, (3 * a * x + 2 * b) * x + c, 6 * a * x + 2 * b


def _main_turnout_hand(layout: dict) -> float:
    first, second, *remaining = layout["xo3_native"]["main_turnout"]["centreline_mm"]
    last = remaining[-1]
    return (second[0] - first[0]) * (last[1] - first[1]) - (second[1] - first[1]) * (
        last[0] - first[0]
    )


def audit_release(release: Xo3Release) -> dict:
    """Compare every source record and independently check nominal XO3 geometry."""
    original, handedness, closer = release.baseline, release.handedness, release.closer
    reference = release.reference_report
    if (
        original["revision"],
        handedness["revision"],
        closer["revision"],
        handedness["based_on_revision"],
        closer["based_on_revision"],
    ) != (
        "R12",
        "R12-XO3-HAND-CANDIDATE",
        "R12-XO3-CLOSER-ALIGNMENT",
        "R12",
        "R12-XO3-HAND-CANDIDATE",
    ):
        raise ValueError("Maryport XO3 revision lineage differs")
    first, second = _changes(original, handedness), _changes(handedness, closer)
    if drift := (first - _SHARED_CHANGES) | (second - _SHARED_CHANGES - _CLOSER_ONLY):
        raise ValueError(f"geometry outside the XO3 scope changed: {', '.join(sorted(drift))}")
    if (
        "xo3_native" in closer
        or any(original[key] != closer[key] for key in reference["fixed_fields"])
        or closer["usable_headshunt_mm"] != 280.0
        or closer["headshunt"][-len(original["headshunt"]) :] != original["headshunt"]
    ):
        raise ValueError("fixed track or retained headshunt evidence differs")
    main_toe = handedness["main_toe"][0] - closer["main_toe"][0]
    yard_toe = handedness["yard_toe"][0] - closer["yard_toe"][0]
    original_heel = original["xo3_native"]["main_turnout"]["host_interval_x_mm"][1]
    heel = closer["main_toe"][0] - (original_heel - original["main_toe"][0])
    rail_end = max(point[0] for path in closer["native_rail_paths"]["xo1_inner"] for point in path)
    nominal = _analytic_audit(closer["xo3_alignment"]["segments"], closer["xo3"])
    curvature = {
        item["revision"]: _sampled_curvature(item["xo3"]) for item in (original, handedness, closer)
    }
    toe_order = [
        item["main_toe"][0] - item["yard_toe"][0] for item in (original, handedness, closer)
    ]
    if not _main_turnout_hand(original) > 0 > _main_turnout_hand(handedness):
        raise ValueError("main-side turnout handedness does not match the recorded trial")
    if not toe_order[0] < 0 < min(toe_order[1:]):
        raise ValueError("XO3 toe order does not match the recorded reversal of facing")
    first_range, second_range, last_range = curvature.values()
    if not (
        min(first_range[1], second_range[1]) > 1e-6 > last_range[1]
        and max(first_range[0], second_range[0], last_range[0]) < -1e-6
    ):
        raise ValueError("sampled curvature disagrees with the historical reversal exercise")
    yard = [point for point in closer["yard"] if point[0] < closer["yard_toe"][0]]
    route = _sampled_curvature([[1750.0, 235.0], *closer["xo3"], *yard])
    headshunt = _sampled_curvature(closer["headshunt"])
    if route[1] > 1e-6 or headshunt[0] < -1e-6:
        raise ValueError("sampled approach or headshunt introduces reverse curvature")
    values = {
        "main_toe_moved_towards_XO1_mm": main_toe,
        "yard_toe_moved_west_mm": yard_toe,
        "nominal_longitudinal_gap_XO1_rail_end_to_XO3_heel_mm": heel - rail_end,
        "min_sampled_analytic_radius_mm": nominal["sampled_minimum_radius_mm"],
        "guaranteed_radius_lower_bound_mm": nominal["continuous_radius_lower_bound_mm"],
        "retained_headshunt_usable_subsection_mm": closer["usable_headshunt_mm"],
    }
    if differences := [
        key
        for key, value in values.items()
        if not isclose(value, reference[key], rel_tol=0, abs_tol=1e-7)
    ]:
        raise ValueError(f"Maryport XO3 measurement differs: {', '.join(differences)}")
    return {
        "source_revision": closer["revision"],
        "source_sha256": release.closer_sha256,
        "archive_sha256": release.archive_sha256,
        "declared_fixed_records": len(reference["fixed_fields"]),
        "changes_original_to_handedness": sorted(first),
        "changes_handedness_to_closer": sorted(second),
        "analytic_checks": nominal,
        "sampled_signed_curvature_per_mm": curvature,
        "approach_through_xo3_curvature_per_mm": route,
        "headshunt_path_curvature_per_mm": headshunt,
        "measurements": values,
    }


def replay(archive: Path, python: Path) -> dict[str, bool]:
    """Run the reviewed generator in a disposable directory against pinned inputs."""
    with TemporaryDirectory(prefix="maryport-xo3-") as name:
        workspace = Path(name)
        with ZipFile(BytesIO(_pack_bytes(archive))) as pack:
            for member in (BASELINE, HANDEDNESS, REBUILD):
                write_bytes(workspace / member, pack.read(member))
        completed = subprocess.run(
            [str(python.absolute()), REBUILD],
            cwd=workspace,
            env={**os.environ, "MPLCONFIGDIR": str(workspace / "matplotlib")},
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode:
            raise ValueError(f"historical XO3 rebuild failed:\n{completed.stderr.strip()}")
        return {
            member: digest((workspace / member).read_bytes()) == SOURCE_HASHES[member]
            for member in (CLOSER, REPORT)
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--replay-python", type=Path, help="Python with historical dependencies installed"
    )
    args = parser.parse_args()
    evidence = audit_release(read_release(args.archive))
    if args.replay_python:
        evidence["replayed_byte_identically"] = replay(args.archive, args.replay_python)
    print(canonical(evidence).decode(), end="")
    return int(not all(evidence.get("replayed_byte_identically", {}).values()))


if __name__ == "__main__":
    raise SystemExit(main())
