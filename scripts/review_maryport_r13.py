"""Measure Maryport R13 junction and doorway findings and draw the reviewed geometry.

Run with the historical replay environment and PYTHONPATH=src. Its pinned Shapely and
Matplotlib dependencies are used only for this source review.
"""

from __future__ import annotations

import argparse
from math import atan2, pi, remainder
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

from railway_track_planner.maryport import import_r13
from railway_track_planner.maryport_xo3 import ARCHIVE_NAME, read_release
from railway_track_planner.storage import layout_hash, recover, write_json
from railway_track_planner.validation import validate

MARYPORT = Path(__file__).resolve().parents[1] / "layouts" / "maryport"
JUNCTIONS = (
    ("DOWN.route/PLATFORM-LINE.route", "outer", "station", (("T1", "t1", 0), ("T2", "t2", -1))),
    ("DOWN.route/XO1.route", "outer", "xo1", (("XO1 Down", "xo_outer_1", 0),)),
    ("DOWN.route/XO2.route", "outer", "xo2", (("XO2 Down", "xo_outer_2", 0),)),
    ("GOODS-SIDING.route/XO3.route", "yard", "xo3", (("XO3 yard", "yard_toe", -1),)),
    ("UP.route/XO1.route", "inner", "xo1", (("XO1 Up", "xo_inner_1", -1),)),
    ("UP.route/XO2.route", "inner", "xo2", (("XO2 Up", "xo_inner_2", -1),)),
    ("UP.route/XO3.route", "inner", "xo3", (("XO3 Up", "main_toe", 0),)),
)


def _xy(point: Point) -> list[float]:
    return [round(point.x, 6), round(point.y, 6)]


def _parts(geometry) -> tuple:
    if geometry.is_empty:
        return ()
    return tuple(geometry.geoms) if hasattr(geometry, "geoms") else (geometry,)


def _chord_heading(line: LineString, station: float) -> float:
    left = line.interpolate(max(0.0, station - 0.5))
    right = line.interpolate(min(line.length, station + 0.5))
    return atan2(right.y - left.y, right.x - left.x)


def junction_check(data: dict, tolerance_mm: float) -> list[dict]:
    """Count exact contacts and localise all near contacts against the named toe datums."""
    datums = data["keypoints"] | {name: data[name] for name in ("main_toe", "yard_toe")}
    results = []
    for pair, host_key, branch_key, toes in JUNCTIONS:
        host = LineString(data[host_key])
        branch = LineString(data[branch_key])
        exact = _parts(host.intersection(branch))
        if any(part.geom_type != "Point" for part in exact):
            raise ValueError(f"{pair}: unexpected coincident centreline span")
        toe_stations = {
            name: branch.project(Point(data[branch_key][index])) for name, _, index in toes
        }
        ranges = {name: 0.0 for name in toe_stations}
        for component in _parts(branch.intersection(host.buffer(tolerance_mm, quad_segs=32))):
            for vertex in component.coords:
                station = branch.project(Point(vertex))
                nearest = min(toe_stations, key=lambda name: abs(toe_stations[name] - station))
                ranges[nearest] = max(ranges[nearest], abs(toe_stations[nearest] - station))

        chord_deltas = {
            name: abs(
                remainder(
                    _chord_heading(host, host.project(Point(data[branch_key][index])))
                    - _chord_heading(branch, toe_stations[name]),
                    pi,
                )
            )
            for name, _, index in toes
        }
        results.append(
            {
                "reported_pair": pair,
                "toes": [
                    {
                        "name": name,
                        "source_datum_mm": _xy(Point(datums[datum])),
                        "sampled_chord_axis_difference_rad": round(chord_deltas[name], 9),
                        "branch_endpoint_to_host_mm": round(
                            host.distance(Point(data[branch_key][index])), 6
                        ),
                        "farthest_near_contact_from_toe_along_branch_mm": round(ranges[name], 6),
                    }
                    for name, datum, index in toes
                ],
                "exact_contact_points_mm": sorted(_xy(point) for point in exact),
                "minimum_sampled_path_separation_mm": round(host.distance(branch), 6),
            }
        )
    return results


def door_check(data: dict) -> dict:
    """Measure each track in the installed and removed doorway states."""
    lift_out = data["ne_lift_out"]
    sweep = Polygon(lift_out["door_swing"])
    deck = Polygon(lift_out["deck"])
    board = Polygon(data["fixed_baseboard_outline"])
    tracks = []
    for direction, host in (("Up", "inner"), ("Down", "outer")):
        full = LineString(data[host])
        insert = LineString(lift_out[f"{direction.lower()}_insert"])
        fixed = unary_union([LineString(section) for section in data["fixed_tracks"][host]])
        overlap = sweep.intersection(full)
        # Clipping can shift a coincident vertex by floating-point roundoff.
        if (
            overlap.difference(insert.buffer(1e-7)).length > 1e-8
            or overlap.difference(deck).length > 1e-8
        ):
            raise ValueError(f"{direction}: track in the sweep falls outside the removable insert")
        tracks.append(
            {
                "track": direction,
                "installed_overlap_mm": round(overlap.length, 6),
                "installed_overlap_limits_mm": sorted(
                    _xy(point) for point in _parts(overlap.boundary)
                ),
                "removed_overlap_mm": round(sweep.intersection(fixed).length, 6),
                "removed_fixed_centreline_clearance_mm": round(sweep.distance(fixed), 6),
            }
        )

    return {
        "tracks": tracks,
        "sweep_to_fixed_board_mm": round(sweep.distance(board), 6),
        "sweep_to_fixed_board_closest_points_mm": [
            _xy(point) for point in nearest_points(sweep, board)
        ],
        "sweep_over_fixed_board_mm2": round(sweep.intersection(board).area, 6),
    }


INK = "#25343c"
TRACK = "#50616b"
ENVELOPE = "#b66b2f"
CONFLICT = "#a93726"
TEAL = "#156a65"
PALE = "#f8f7f1"


def _line(ax, coords, colour=TRACK, width=1.3, **options) -> None:
    x, y = zip(*coords, strict=True)
    ax.plot(x, y, color=colour, lw=width, **options)


def _fill(ax, coords, colour, **options) -> None:
    x, y = zip(*coords, strict=True)
    ax.fill(x, y, facecolor=colour, **options)


def _axes(ax, xlim, ylim) -> None:
    ax.set(xlim=xlim, ylim=ylim, aspect="equal", facecolor=PALE)
    ax.tick_params(labelsize=8, colors=TRACK)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("bottom", "left"):
        ax.spines[side].set_color("#adb5b3")


def _plot_tracks(ax, data: dict) -> None:
    for key in (
        "outer",
        "inner",
        "station",
        "yard",
        "yard_tangent_and_headshunt",
        "xo1",
        "xo2",
        "xo3",
    ):
        _line(ax, data[key], TEAL if key in ("xo1", "xo2", "xo3", "station") else TRACK)
    _fill(ax, data["platform"], "#d9d6c6", edgecolor="none", zorder=0)


def _callout(ax, text, point, position) -> None:
    ax.annotate(
        text,
        point,
        xytext=position,
        color=INK,
        fontsize=8.5,
        va="center",
        zorder=10,
        bbox={"boxstyle": "round,pad=.2", "fc": PALE, "ec": "none", "alpha": 0.95},
        arrowprops={"arrowstyle": "-", "color": "#667576", "lw": 0.8},
    )


def _save(figure, output: Path, name: str, source_hash: str) -> None:
    figure.savefig(
        output / f"{name}.png",
        dpi=170,
        facecolor=PALE,
        metadata={"SourceSHA256": source_hash, "Revision": "Maryport R13"},
    )


def draw_junctions(data: dict, findings: list[dict], output: Path, source_hash: str) -> None:
    import matplotlib.pyplot as plt

    figure = plt.figure(figsize=(11.3, 6.5), facecolor=PALE, layout="constrained")
    layout = figure.add_gridspec(3, 2, width_ratios=(0.92, 1.3))
    overview = figure.add_subplot(layout[:, 0])
    _axes(overview, (-40, 2790), (-30, 3380))
    overview.set_title("Accepted layout", loc="left", color=INK, fontweight="bold")
    _plot_tracks(overview, data)
    _line(overview, data["fixed_baseboard_outline"], "#a39e8c", 0.8)
    _fill(overview, data["ne_lift_out"]["door_swing"], ENVELOPE, alpha=0.18, edgecolor="none")
    for text, point, label in (
        ("T2 and XO2", (412, 2816), (580, 2500)),
        ("T1 and XO1", (412, 524), (465, 845)),
        ("XO3", (1436, 235), (1710, 605)),
        ("NE lift-out", (2220, 3060), (1750, 2650)),
    ):
        _callout(overview, text, point, label)
    overview.set(xlabel="Room X (mm)", ylabel="Room Y (mm)")

    positions = {
        "T2": (500, 2710),
        "XO2 Down": (175, 2930),
        "XO2 Up": (930, 2965),
        "T1": (450, 648),
        "XO1 Down": (175, 405),
        "XO1 Up": (900, 103),
        "XO3 yard": (904, 455),
        "XO3 Up": (1385, 122),
    }
    for index, (heading, xlim, ylim, names) in enumerate(
        (
            ("North throat", (145, 1240), (2580, 3250), ("T2", "XO2 Down", "XO2 Up")),
            ("South throat", (145, 1240), (65, 730), ("T1", "XO1 Down", "XO1 Up")),
            ("Goods crossover", (780, 1570), (80, 490), ("XO3 yard", "XO3 Up")),
        )
    ):
        ax = figure.add_subplot(layout[index, 1])
        _axes(ax, xlim, ylim)
        _plot_tracks(ax, data)
        ax.set_title(heading, loc="left", color=INK, fontweight="bold", fontsize=10)
        for row in findings:
            for toe in row["toes"]:
                name = toe["name"]
                x, y = toe["source_datum_mm"]
                if name in names:
                    ax.scatter(x, y, s=43, facecolors=PALE, edgecolors=TEAL, zorder=4)
                    _callout(ax, name, (x, y), positions[name])
        if index == 2:
            seam = data["seams"][2]
            _line(ax, seam, "#9b7654", 0.9, linestyle="--", zorder=2)
            _callout(ax, "SEAM-03", (1335, 378), (1225, 453))
            ax.set_xlabel("Room X (mm)")
    figure.suptitle(
        "Maryport R13  |  Seven junction findings, eight turnout toes",
        color=INK,
        fontweight="bold",
        fontsize=18,
    )
    _save(figure, output, "junction-review", source_hash)
    plt.close(figure)


def draw_door(data: dict, result: dict, output: Path, source_hash: str) -> None:
    import matplotlib.pyplot as plt

    lift_out = data["ne_lift_out"]
    sweep = Polygon(lift_out["door_swing"])
    figure, axes = plt.subplots(1, 2, figsize=(11.3, 5.0), facecolor=PALE, layout="constrained")
    for installed, ax in zip((True, False), axes, strict=True):
        _axes(ax, (1490, 2670), (2440, 3410))
        _fill(ax, data["fixed_baseboard_outline"], "#d9d6c6", edgecolor="#9d9989", linewidth=0.8)
        _fill(
            ax,
            lift_out["door_swing"],
            ENVELOPE,
            alpha=0.19,
            edgecolor=ENVELOPE,
            linewidth=1.1,
            zorder=3,
        )
        _line(ax, lift_out["door_swing"], ENVELOPE, 0.8, zorder=4)
        if installed:
            _fill(
                ax, lift_out["deck"], "#8dbcb2", alpha=0.63, edgecolor=TEAL, linewidth=1.0, zorder=2
            )
        for host, direction in (("inner", "up"), ("outer", "down")):
            for section in data["fixed_tracks"][host]:
                _line(ax, section, INK, 1.5, zorder=5)
            if installed:
                insert = LineString(lift_out[f"{direction}_insert"])
                _line(ax, insert.coords, TEAL, 1.7, zorder=5)
                for section in _parts(insert.intersection(sweep)):
                    _line(ax, section.coords, CONFLICT, 2.6, zorder=6)
        _callout(ax, "Modelled door sweep", (1990, 3080), (1720, 3320))
        ax.set(xlabel="Room X (mm)", ylabel="Room Y (mm)")
    axes[0].set_title(
        "Deck installed  |  Door clashes with both tracks",
        loc="left",
        color=INK,
        fontweight="bold",
        fontsize=10.5,
    )
    axes[1].set_title(
        "Deck removed  |  Fixed track clears the sweep",
        loc="left",
        color=INK,
        fontweight="bold",
        fontsize=10.5,
    )
    for index, (direction, position) in enumerate((("down", (1770, 3235)), ("up", (1810, 2890)))):
        insert = LineString(lift_out[f"{direction}_insert"])
        point = insert.intersection(sweep).interpolate(0.51, normalized=True)
        length = result["tracks"][1 - index]["installed_overlap_mm"]
        _callout(
            axes[0], f"{direction.title()}  {length:.2f} mm in sweep", (point.x, point.y), position
        )
    gap = result["sweep_to_fixed_board_closest_points_mm"]
    _line(axes[1], gap, TEAL, 2.0, zorder=7)
    midpoint = [(gap[0][index] + gap[1][index]) / 2 for index in range(2)]
    _callout(
        axes[1],
        f"{result['sweep_to_fixed_board_mm']:.2f} mm to fixed board",
        midpoint,
        (1780, 2548),
    )
    figure.suptitle(
        "Maryport R13  |  North-east door in two lift-out states",
        color=INK,
        fontweight="bold",
        fontsize=18,
    )
    _save(figure, output, "door-sweep-review", source_hash)
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    accepted = recover(MARYPORT / "state.json")
    source_hash = layout_hash(accepted)
    archive = MARYPORT / "historical-xo3" / ARCHIVE_NAME
    release = read_release(archive)
    if accepted.revision != "R13" or source_hash != layout_hash(import_r13(archive)):
        raise ValueError("The accepted layout differs from the R13 archive projection")
    door_fields = ("inner", "outer", "ne_lift_out", "fixed_tracks", "fixed_baseboard_outline")
    if any(release.baseline[field] != release.closer[field] for field in door_fields):
        raise ValueError("The R13 doorway differs from the accepted R12 source")
    findings = validate(accepted)
    if {finding.subject for finding in findings if finding.rule == "GEO-006"} != {
        row[0] for row in JUNCTIONS
    } or {finding.subject for finding in findings if finding.rule == "CLR-002"} != {
        "UP.route",
        "DOWN.route",
    }:
        raise ValueError("The validator's finding list differs from the R13 reviewed cases")
    data = release.closer
    junctions = junction_check(data, accepted.rules.endpoint_mm)
    door = door_check(data)
    seam_contact = LineString(data["xo3"]).intersection(LineString(data["seams"][2]))
    if not isinstance(seam_contact, Point):
        raise ValueError("Expected one nominal XO3 centreline crossing of SEAM-03")
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(
        args.output / "measurements.json",
        {
            "layout_sha256": source_hash,
            "archive_sha256": release.archive_sha256,
            "source_member_sha256": release.closer_sha256,
            "centreline_tolerance_mm": accepted.rules.endpoint_mm,
            "junctions": junctions,
            "door": door,
            "door_source_fields_unchanged_from_r12": list(door_fields),
            "xo3_seam03_contact_mm": _xy(seam_contact),
            "xo3_nominal_main_host_x_limits_mm": data["xo3_alignment"][
                "nominal_host_intervals_x_mm"
            ]["main"],
        },
    )
    draw_junctions(data, junctions, args.output, source_hash)
    draw_door(data, door, args.output, source_hash)


if __name__ == "__main__":
    main()
