"""Export an immutable R13 reference for the worked XO3 comparison.

From the repository root, run with the planner environment:
    .venv/bin/python playbook/maryport_xo3_assets.py
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from itertools import pairwise
from math import atan2, comb, cos, degrees, fsum, hypot, sin, tan
from pathlib import Path

from illustrations import COPPER, INK, MUTED, PALE, TEAL, dot, group, label, panel, rail

from railway_track_planner.maryport_xo3 import ARCHIVE_NAME, read_release
from railway_track_planner.storage import layout_hash, recover, write_json

ROOT = Path(__file__).resolve().parents[1]
MARYPORT = ROOT / "layouts" / "maryport"
ASSETS = Path(__file__).resolve().parent / "assets" / "maryport-xo3"
FROZEN_LAYOUT = "8e3cad0d317b4cbb1bae9f123be0cea06c26ff3f27d83420d024dca546027f6f"
FROZEN_MEMBER = "0ed68f0a7b67b9c3ce41b051d12b2e7370d41ba569e63efe3b6b4451189b5840"

# Original room coordinates, limited to the Workington detail around XO3.
FRAME = (680.0, 145.0, 1650.0, 485.0)


def clipped_edge(
    a: Sequence[float],
    b: Sequence[float],
) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Retain the part of a source segment inside the reference frame."""
    left, bottom, right, top = FRAME
    dx, dy = b[0] - a[0], b[1] - a[1]
    lo, hi = 0.0, 1.0
    for origin, step, minimum, maximum in ((a[0], dx, left, right), (a[1], dy, bottom, top)):
        if step == 0.0:
            if not minimum <= origin <= maximum:
                return None
        else:
            enter, leave = sorted(((minimum - origin) / step, (maximum - origin) / step))
            lo, hi = max(lo, enter), min(hi, leave)
    if lo >= hi:
        return None

    def at(t: float) -> tuple[float, float]:
        if t == 0.0:
            return a[0], a[1]
        if t == 1.0:
            return b[0], b[1]
        return a[0] + t * dx, a[1] + t * dy

    return at(lo), at(hi)


def clipped_runs(points: Sequence[Sequence[float]]) -> list[list[tuple[float, float]]]:
    runs = []
    for a, b in pairwise(points):
        edge = clipped_edge(a, b)
        if edge is None or edge[0] == edge[1]:
            continue
        start, end = edge
        if runs and runs[-1][-1] == start:
            runs[-1].append(end)
        else:
            runs.append([start, end])
    return runs


def reference_paths(data: dict) -> list[tuple[str, list, int]]:
    return [
        ("R13_UP", data["inner"], 5),
        ("R13_DOWN", data["outer"], 8),
        ("R13_YARD", data["yard"], 3),
        ("R13_HEADSHUNT", data["yard_tangent_and_headshunt"], 8),
        ("R13_XO1", data["xo1"], 8),
        ("R13_XO3", data["xo3"], 4),
        ("R13_FASCIA", data["fascia"], 8),
        ("R13_SEAM03", data["seams"][2], 1),
    ]


def write_dxf(data: dict) -> None:
    """Write LINE-only DXF entities readable as Templot background shapes."""
    codes = []

    def record(*entries: tuple[int, str | float | int]) -> None:
        for code, value in entries:
            codes.extend((str(code), str(value)))

    def line(layer: str, start: tuple[float, float], end: tuple[float, float]) -> None:
        record(
            (0, "LINE"),
            (8, layer),
            (10, f"{start[0]:.10f}"),
            (20, f"{start[1]:.10f}"),
            (30, 0),
            (11, f"{end[0]:.10f}"),
            (21, f"{end[1]:.10f}"),
            (31, 0),
        )

    paths = reference_paths(data)
    layers = [(name, colour) for name, _, colour in paths] + [
        ("TOE_DATUM", 1),
        ("NOMINAL_CUT", 6),
        ("CHECK_100_MM", 2),
    ]
    record((999, f"Maryport R13 frozen centreline reference SHA256 {FROZEN_LAYOUT}"))
    record(
        (0, "SECTION"),
        (2, "HEADER"),
        (9, "$ACADVER"),
        (1, "AC1015"),
        (9, "$INSUNITS"),
        (70, 4),
        (0, "ENDSEC"),
    )
    record((0, "SECTION"), (2, "TABLES"), (0, "TABLE"), (2, "LAYER"), (70, len(layers) + 1))
    for layer, colour in [("0", 7), *layers]:
        record((0, "LAYER"), (2, layer), (70, 0), (62, colour), (6, "CONTINUOUS"))
    record((0, "ENDTAB"), (0, "ENDSEC"), (0, "SECTION"), (2, "ENTITIES"))
    for layer, points, _ in paths:
        for run in clipped_runs(points):
            for a, b in pairwise(run):
                line(layer, a, b)

    def cross(layer: str, point: tuple[float, float]) -> None:
        x, y = point
        line(layer, (x - 4, y), (x + 4, y))
        line(layer, (x, y - 4), (x, y + 4))

    for name in ("yard_toe", "main_toe"):
        cross("TOE_DATUM", data[name])
    for segment in data["xo3_alignment"]["segments"][:2]:
        coefficients = [row[-1] for row in segment["polynomial_coefficients"]]
        length = segment["x_nodes_mm"][-1] - segment["x_nodes_mm"][-2]
        y = 0.0
        for coefficient in coefficients:
            y = y * length + coefficient
        cross("NOMINAL_CUT", (segment["x_nodes_mm"][-1], y))
    line("CHECK_100_MM", (720.0, 460.0), (820.0, 460.0))
    record((0, "ENDSEC"), (0, "EOF"))
    (ASSETS / "frozen-r13.dxf").write_text("\n".join(codes) + "\n", encoding="ascii")


@dataclass(frozen=True)
class AlignmentSample:
    x: float
    y: float
    heading: float
    curvature: float

    def offset(self, amount: float) -> tuple[float, float]:
        return self.x - amount * sin(self.heading), self.y + amount * cos(self.heading)


def derivative(points: Sequence[Sequence[float]]) -> tuple[tuple[float, float], ...]:
    degree = len(points) - 1
    return tuple(((b[0] - a[0]) * degree, (b[1] - a[1]) * degree) for a, b in pairwise(points))


def bezier(points: Sequence[Sequence[float]], t: float) -> tuple[float, float]:
    degree = len(points) - 1
    values = tuple(comb(degree, i) * t**i * (1.0 - t) ** (degree - i) for i in range(len(points)))
    return (
        fsum(weight * point[0] for weight, point in zip(values, points, strict=True)),
        fsum(weight * point[1] for weight, point in zip(values, points, strict=True)),
    )


def zero(function: Callable[[float], float], a: float, b: float) -> float:
    start, end = function(a), function(b)
    if start == 0.0:
        return a
    if end == 0.0:
        return b
    if (start > 0.0) == (end > 0.0):
        raise ValueError("the XO3 study station was not bracketed")
    for _ in range(53):
        middle = (a + b) / 2.0
        if (function(middle) > 0.0) == (start > 0.0):
            a = middle
        else:
            b = middle
    return (a + b) / 2.0


def yard_host(controls: list) -> Callable[[float], AlignmentSample]:
    """Recover the nominal yard lead from its archived east-to-west quintic."""
    first = derivative(controls)
    second = derivative(first)

    def sample(x: float) -> AlignmentSample:
        t = zero(lambda t: bezier(controls, t)[0] - x, 0.0, 1.0)
        _, y = bezier(controls, t)
        u, v = bezier(first, t)
        a, b = bezier(second, t)
        # Reverse the first derivative to report heading and signed curvature eastbound.
        return AlignmentSample(x, y, atan2(-v, -u), (v * a - u * b) / hypot(u, v) ** 3)

    return sample


def nominal_branch(segment: dict) -> Callable[[float], AlignmentSample]:
    nodes = segment["x_nodes_mm"]
    columns = tuple(zip(*segment["polynomial_coefficients"], strict=True))

    def sample(x: float) -> AlignmentSample:
        if not nodes[0] <= x <= nodes[-1]:
            raise ValueError("the requested station falls outside the nominal yard-side cubic")
        index = min(bisect_right(nodes, x) - 1, len(columns) - 1)
        d = x - nodes[index]
        a, b, c, e = columns[index]
        y = ((a * d + b) * d + c) * d + e
        slope = (3.0 * a * d + 2.0 * b) * d + c
        second = 6.0 * a * d + 2.0 * b
        return AlignmentSample(x, y, atan2(slope, 1.0), second / hypot(1.0, slope) ** 3)

    return sample


def gauge_pair(host: Callable, branch: Callable, half_gauge: float) -> tuple:
    """Locate the crossing of two nominal offset faces around the documented yard vee."""

    def at_world_x(curve: Callable, x: float, offset: float) -> AlignmentSample:
        station = zero(lambda s: curve(s).offset(offset)[0] - x, x - half_gauge, x + half_gauge)
        return curve(station)

    def gap(x: float) -> float:
        host_y = at_world_x(host, x, -half_gauge).offset(-half_gauge)[1]
        branch_y = at_world_x(branch, x, half_gauge).offset(half_gauge)[1]
        return host_y - branch_y

    x = zero(gap, 1080.0, 1110.0)
    host_station = at_world_x(host, x, -half_gauge)
    branch_station = at_world_x(branch, x, half_gauge)
    return host_station.offset(-half_gauge), host_station, branch_station


def length_between(curve: Callable, a: float, b: float, parts: int = 64) -> float:
    step = (b - a) / parts
    return (
        step
        * fsum(
            (1 if i in (0, parts) else 4 if i % 2 else 2) / cos(curve(a + step * i).heading)
            for i in range(parts + 1)
        )
        / 3.0
    )


def fields(sample: AlignmentSample) -> dict:
    return {
        "point_mm": [round(sample.x, 8), round(sample.y, 8)],
        "eastbound_heading_deg": round(degrees(sample.heading), 8),
        "eastbound_curvature_per_mm": round(sample.curvature, 11),
        "radius_mm": round(1.0 / abs(sample.curvature), 6)
        if abs(sample.curvature) > 1e-12
        else None,
    }


def circular_continuation(
    start: AlignmentSample,
    length: float,
    curvature: float,
) -> AlignmentSample:
    bearing = start.heading + curvature * length
    return AlignmentSample(
        start.x + (sin(bearing) - sin(start.heading)) / curvature,
        start.y + (cos(start.heading) - cos(bearing)) / curvature,
        bearing,
        curvature,
    )


def local_comparison(data: dict) -> dict:
    """Compare continuation rules from a shared pose over one equal-length interval."""
    host = yard_host(data["lead_controls"])
    segment, connector, main = data["xo3_alignment"]["segments"]
    branch = nominal_branch(segment)
    crossing, host_start, start = gauge_pair(host, branch, data["gauge_mm"] / 2.0)
    target = branch(segment["x_nodes_mm"][-1])
    length = length_between(branch, start.x, target.x, 256)
    if abs(length - length_between(branch, start.x, target.x, 512)) > 1e-9:
        raise ValueError("the nominal branch length did not converge")

    host_end = host(
        zero(
            lambda x: length_between(host, host_start.x, x) - length,
            host_start.x,
            host_start.x + length + 0.01,
        )
    )
    rotation = start.heading - host_start.heading
    dx, dy = host_end.x - host_start.x, host_end.y - host_start.y
    regular = AlignmentSample(
        start.x + dx * cos(rotation) - dy * sin(rotation),
        start.y + dx * sin(rotation) + dy * cos(rotation),
        host_end.heading + rotation,
        host_end.curvature,
    )
    curviform = circular_continuation(start, length, start.curvature)
    toe = host(data["yard_toe"][0])
    host_length = length_between(host, toe.x, host_start.x, 256)
    seed_radius = 993.53
    constant_host = circular_continuation(toe, host_length, 1.0 / seed_radius)

    def residual(sample: AlignmentSample) -> dict:
        return fields(sample) | {
            "distance_from_r13_cut_mm": round(hypot(sample.x - target.x, sample.y - target.y), 8),
            "heading_minus_r13_cut_deg": round(degrees(sample.heading - target.heading), 8),
        }

    return {
        "layout_sha256": FROZEN_LAYOUT,
        "source_member_sha256": FROZEN_MEMBER,
        "scope": "Local centreline continuations only, with eastbound headings.",
        "gauge_mm": data["gauge_mm"],
        "yard_toe": fields(toe),
        "main_toe_mm": data["main_toe"],
        "frozen_main_cut": fields(nominal_branch(connector)(main["x_nodes_mm"][0])),
        "seam03_on_xo3": fields(nominal_branch(main)(data["seams"][2][0][0])),
        "nominal_local_intersection_angle_deg": round(
            degrees(host_start.heading - start.heading), 8
        ),
        "nominal_local_intersection_equivalent_ram": round(
            1.0 / tan(host_start.heading - start.heading), 6
        ),
        "nominal_gauge_line_intersection_mm": [round(coordinate, 8) for coordinate in crossing],
        "paired_host_station": fields(host_start),
        "paired_branch_station": fields(start),
        "frozen_yard_cut": fields(target),
        "equal_length_mm": round(length, 9),
        "native_constant_host_seed_check": {
            "scope": "Rigid toe alignment of the detached native trials' common host radius.",
            "templot_main_road_radius_mm": -seed_radius,
            "length_to_paired_host_station_mm": round(host_length, 9),
            "result": fields(constant_host),
            "position_miss_mm": round(
                hypot(constant_host.x - host_start.x, constant_host.y - host_start.y), 9
            ),
            "heading_miss_deg": round(degrees(constant_host.heading - host_start.heading), 9),
        },
        "regular_like": {
            "curvature_rule": "Rigidly displaced and rotated yard host curvature over the interval.",
            **residual(regular),
        },
        "curviform_like": {
            "curvature_rule": "Constant continuation of the initial nominal branch curvature.",
            **residual(curviform),
        },
    }


def write_diagram(data: dict, measurements: dict) -> None:
    """Draw the frozen context and the magnified results side-by-side."""
    _, _, right, _ = FRAME

    def view(point: Sequence[float]) -> tuple[float, float]:
        return 65.0 + (point[0] - FRAME[0]) * 0.76, 406.0 - (point[1] - FRAME[1]) * 0.76

    def mark(point: Sequence[float], text: str, tx: int, ty: int, colour: str = TEAL) -> str:
        x, y = view(point)
        return (
            dot(round(x), round(y), colour, 5)
            + rail(f"M {x:.3f} {y:.3f} L {tx} {ty + 5}", colour, 1.0)
            + label(tx, ty, text, "note", "middle")
        )

    traces = []
    for name, points, _ in reference_paths(data):
        colour = {"R13_XO3": TEAL, "R13_UP": "#52695d", "R13_SEAM03": COPPER}.get(name, "#8b998e")
        width = {"R13_XO3": 3.3, "R13_UP": 1.8, "R13_SEAM03": 1.1}.get(name, 1.3)
        dash = "5 5" if name == "R13_SEAM03" else ""
        for run in clipped_runs(points):
            line = "M " + " L ".join(f"{x:.3f} {y:.3f}" for x, y in map(view, run))
            traces.append(rail(line, colour, width, dash=dash))

    branch = measurements["paired_branch_station"]["point_mm"]
    cut = measurements["frozen_yard_cut"]["point_mm"]
    interval = [point for point in data["xo3"] if branch[0] < point[0] < cut[0]]
    highlighted = map(view, (cut, *interval, branch))
    traces.append(rail("M " + " L ".join(f"{x:.3f} {y:.3f}" for x, y in highlighted), COPPER, 4.8))
    output = [
        panel(45, 114, 777, 357),
        label(70, 147, "Frozen Workington plan", "heading"),
        *traces,
        mark(data["yard_toe"], "Yard toe", 198, 180),
        mark(data["main_toe"], "Up main toe", 690, 429),
        mark(cut, "Yard cut", 463, 371),
        mark(
            measurements["nominal_gauge_line_intersection_mm"],
            "Approximate nominal crossing",
            404,
            240,
            COPPER,
        ),
        label(round(view((1335.0, 450.0))[0]), 173, "SEAM-03", "small", "middle"),
        label(round(view((right, 145.0))[0]), 450, "Room coordinates in model mm", "small", "end"),
        panel(842, 114, 354, 357),
        label(866, 147, "At the fixed yard cut", "heading"),
        label(866, 174, f"Equal continuation · {measurements['equal_length_mm']:.3f} mm", "note"),
        label(866, 197, "Position miss shown magnified", "small"),
    ]
    for y, key, title, colour in (
        (240, "regular_like", "Regular-like · host curvature", COPPER),
        (343, "curviform_like", "Curviform-like · branch curvature", TEAL),
    ):
        result = measurements[key]
        miss = result["distance_from_r13_cut_mm"]
        output.extend(
            (
                label(866, y, title, "label"),
                rail(f"M 868 {y + 18} H {868 + miss * 17300:.3f}", colour, 5),
                label(
                    866,
                    y + 46,
                    f"{miss:.5f} mm miss  ·  {result['heading_minus_r13_cut_deg']:+.5f}°",
                    "note",
                ),
            )
        )
    output.extend(
        (
            label(45, 517, "Both sampled rules bend the same way here.", "label"),
            label(
                45,
                545,
                "The yard host bends left more sharply than the accepted branch. Local residuals do not establish native rail fit.",
                "note",
            ),
        )
    )
    chart = "\n".join(
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 576" role="img" aria-labelledby="title desc">',
            '<title id="title">Maryport R13 XO3 · regular-like and curviform-like comparison</title>',
            '<desc id="desc">Frozen Workington geometry and equal-length continuation residuals at the yard cut.</desc>',
            f'<rect width="1240" height="576" fill="{PALE}"/>',
            f"<style>text{{font-family:DejaVu Sans,sans-serif;fill:{INK}}}.title{{font-size:34px;font-weight:700}}"
            f".subtitle,.note{{font-size:16px;fill:{MUTED}}}.heading{{font-size:21px;font-weight:700}}"
            f".label{{font-size:16px;font-weight:600}}.small{{font-size:13px;fill:{MUTED}}}</style>",
            label(45, 55, "Maryport R13 XO3  |  Which curvature continues?", "title"),
            label(
                45,
                85,
                "Local nominal comparison · both trials start at the same branch pose",
                "subtitle",
            ),
            group(0, 0, "".join(output)),
            "</svg>",
            "",
        )
    )
    (ASSETS / "vee-comparison.svg").write_text(chart, encoding="utf-8")


def main() -> None:
    layout = recover(MARYPORT / "state.json")
    release = read_release(MARYPORT / "historical-xo3" / ARCHIVE_NAME)
    if layout.revision != "R13" or layout_hash(layout) != FROZEN_LAYOUT:
        raise ValueError("the accepted layout differs from the frozen XO3 example")
    if release.closer_sha256 != FROZEN_MEMBER:
        raise ValueError("the nominal archive differs from the frozen XO3 example")
    ASSETS.mkdir(parents=True, exist_ok=True)
    data = release.closer
    write_dxf(data)
    measurements = local_comparison(data)
    write_json(ASSETS / "measurements.json", measurements)
    write_diagram(data, measurements)


if __name__ == "__main__":
    main()
