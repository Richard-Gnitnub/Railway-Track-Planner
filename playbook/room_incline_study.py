"""Generate the Maryport room incline study from the accepted nominal layout."""

import argparse
import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import pairwise
from math import ceil, cos, dist, hypot, isclose, pi, sin
from pathlib import Path

from illustrations import ASSETS, COPPER, INK, LINE, TEAL, document, dot, label, panel, rail

from railway_track_planner.maryport_operations import load_operations

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "layouts/maryport/state.json"
WALL_OFFSET_MM = 100.0
CORNER_RADIUS_MM = 650.0
EASEMENT_MM = 300.0
TRIAL_GRADE_PERCENT = 2.0
TARGET_RISE_MM = 270.0
DOOR_PROTECTION_MM = 75.0
STACK_MM = 12.0
SAMPLE_STEP_MM = 5.0
ROUTE_NAMES = ("Open around three corners", "One full lap", "Two full laps")
XY = tuple[float, float]
Station = tuple[float, XY]
Transform = Callable[[XY], XY]


@dataclass(frozen=True)
class MainLine:
    name: str
    points: tuple[XY, ...]
    fitted_mm: float
    fixed_mm: float


@dataclass(frozen=True)
class Study:
    revision: str
    sha256: str
    room: tuple[XY, ...]
    sweep: tuple[XY, ...]
    width_mm: float
    depth_mm: float
    mains: tuple[MainLine, ...]
    open_route: tuple[Station, ...]
    lap_route: tuple[Station, ...]
    open_door_gap_mm: float
    protected_door_run_mm: tuple[float, float]

    @property
    def runs_mm(self) -> tuple[float, float, float]:
        lap_mm = self.lap_route[-1][0]
        return self.open_route[-1][0], lap_mm, 2 * lap_mm

    @property
    def two_lap_grade_percent(self) -> float:
        return grade_for(TARGET_RISE_MM, self.runs_mm[-1])

    @property
    def minimum_pitch_mm(self) -> float:
        # Relative height between coincident positions increases while the lower
        # lap eases in, then decreases while the upper lap eases out.
        _, lap_mm, two_laps_mm = self.runs_mm
        return elevation(lap_mm, two_laps_mm, self.two_lap_grade_percent)


def line_points(start: XY, end: XY) -> tuple[Station, ...]:
    length = dist(start, end)
    count = max(1, ceil(length / SAMPLE_STEP_MM))
    return tuple(
        (
            length * index / count,
            (
                start[0] + (end[0] - start[0]) * index / count,
                start[1] + (end[1] - start[1]) * index / count,
            ),
        )
        for index in range(count + 1)
    )


def arc_points(centre: XY, start_angle: float) -> tuple[Station, ...]:
    length = pi * CORNER_RADIUS_MM / 2
    count = ceil(length / SAMPLE_STEP_MM)
    return tuple(
        (
            length * index / count,
            (
                centre[0] + CORNER_RADIUS_MM * cos(start_angle + pi * index / (2 * count)),
                centre[1] + CORNER_RADIUS_MM * sin(start_angle + pi * index / (2 * count)),
            ),
        )
        for index in range(count + 1)
    )


def join(*segments: tuple[Station, ...]) -> tuple[Station, ...]:
    result = list(segments[0])
    for segment in segments[1:]:
        if dist(result[-1][1], segment[0][1]) > 1e-8:
            raise ValueError("Incline plan contains a disconnected joint")
        offset = result[-1][0]
        result.extend((offset + s, point) for s, point in segment[1:])
    return tuple(result)


def segment_distance(point: XY, start: XY, end: XY) -> float:
    dx, dy = end[0] - start[0], end[1] - start[1]
    projection = ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / (dx * dx + dy * dy)
    fraction = max(0.0, min(1.0, projection))
    return hypot(point[0] - start[0] - fraction * dx, point[1] - start[1] - fraction * dy)


def sweep_distance(point: XY, edges: tuple[tuple[XY, XY], ...]) -> float:
    x, y = point
    crossings = sum(
        (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
        for a, b in edges
    )
    return 0.0 if crossings % 2 else min(segment_distance(point, a, b) for a, b in edges)


def load_study() -> Study:
    operations = load_operations(STATE)
    layout = operations.layout
    features = {
        feature.id: tuple((p.x, p.y) for p in feature.points)
        for feature in layout.features
        if feature.id in ("ROOM", "NE-DOOR-SWING")
    }
    room, sweep = features["ROOM"], features["NE-DOOR-SWING"]
    width = max(point[0] for point in room)
    depth = max(point[1] for point in room)
    if set(room) != {(0, 0), (width, 0), (width, depth), (0, depth)}:
        raise ValueError(
            "This incline corridor uses a rectangular room with its origin in the south-west"
        )
    x0, x1 = WALL_OFFSET_MM, width - WALL_OFFSET_MM
    y0, y1 = WALL_OFFSET_MM, depth - WALL_OFFSET_MM
    radius = CORNER_RADIUS_MM
    start, open_end = (1550.0, y1), (x1, 2550.0)
    if not (x0 + radius < start[0] < x1 - radius and y0 + radius < open_end[1] < y1 - radius):
        raise ValueError("Illustrative landings no longer fit on the straight approaches")

    around_three_corners = (
        line_points(start, (x0 + radius, y1)),
        arc_points((x0 + radius, y1 - radius), pi / 2),
        line_points((x0, y1 - radius), (x0, y0 + radius)),
        arc_points((x0 + radius, y0 + radius), pi),
        line_points((x0 + radius, y0), (x1 - radius, y0)),
        arc_points((x1 - radius, y0 + radius), 3 * pi / 2),
    )
    open_route = join(*around_three_corners, line_points((x1, y0 + radius), open_end))
    lap_route = join(
        *around_three_corners,
        line_points((x1, y0 + radius), (x1, y1 - radius)),
        arc_points((x1 - radius, y1 - radius), 0),
        line_points((x1 - radius, y1), start),
    )
    expected_lap = 2 * (x1 - x0 + y1 - y0 - 4 * radius) + 2 * pi * radius
    if not isclose(lap_route[-1][0], expected_lap):
        raise ValueError("Incline lap does not match its four-corner plan length")

    edges = tuple((a, b) for a, b in pairwise((*sweep, sweep[0])) if a != b)
    half_step = SAMPLE_STEP_MM / 2
    open_gap = min(sweep_distance(p, edges) for _, p in open_route) - half_step
    door_hits = [
        s for s, p in lap_route if sweep_distance(p, edges) <= DOOR_PROTECTION_MM + half_step
    ]
    raw_hits = [s for s, p in lap_route if sweep_distance(p, edges) == 0]
    if not raw_hits or open_gap < DOOR_PROTECTION_MM:
        raise ValueError("Expected the open route to clear the door and the full lap to cross it")
    protected_door = door_hits[0] - half_step, door_hits[-1] + half_step
    if not open_route[-1][0] < protected_door[0] <= protected_door[1] < lap_route[-1][0]:
        raise ValueError("Expected the protected door section on the full-lap connection")

    routes = {route.id: route for element in layout.elements for route in element.routes}
    mains = []
    for span in operations.lift_out_spans:
        route = routes[span.route]
        points = tuple((p.x, p.y) for p in route.curves[0].points)
        mains.append(
            MainLine(
                span.route.removesuffix(".route"),
                points,
                route.length,
                route.length - (span.end_mm - span.start_mm),
            )
        )
    return Study(
        layout.revision,
        operations.source_sha256,
        room,
        sweep,
        width,
        depth,
        tuple(mains),
        open_route,
        lap_route,
        open_gap,
        protected_door,
    )


def elevation(station_mm: float, run_mm: float, grade_percent: float) -> float:
    """Railhead height above the lower datum with linear grade easements."""
    grade = grade_percent / 100
    if station_mm < EASEMENT_MM:
        return grade * station_mm**2 / (2 * EASEMENT_MM)
    if station_mm <= run_mm - EASEMENT_MM:
        return grade * (station_mm - EASEMENT_MM / 2)
    return grade * (run_mm - EASEMENT_MM) - grade * (run_mm - station_mm) ** 2 / (2 * EASEMENT_MM)


def grade_for(rise_mm: float, run_mm: float) -> float:
    return 100 * rise_mm / (run_mm - EASEMENT_MM)


def path(points: Iterable[XY], transform: Transform) -> str:
    return "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in map(transform, points))


def filled_path(points: Iterable[XY], transform: Transform, fill: str, edge: str) -> str:
    return f'<path d="{path(points, transform)} Z" fill="{fill}" stroke="{edge}" stroke-width="1"/>'


def drawing(study: Study) -> str:
    open_mm, lap_mm, two_lap_mm = study.runs_mm

    def map_room(point: XY) -> XY:
        return 76 + point[0] * 0.147, 189 + (study.depth_mm - point[1]) * 0.147

    def map_profile(point: XY) -> XY:
        station, height = point
        return 638 + station / 1000 * 28.5, 710 - height * 0.82

    parts = [
        panel(34, 114, 518, 668),
        panel(574, 114, 712, 244),
        panel(574, 380, 712, 402),
        label(56, 150, "Surveyed room and plan corridors", "heading"),
        label(
            56,
            175,
            f"Maryport {study.revision} · {study.width_mm:,.0f} × {study.depth_mm:,.0f} mm · north up",
            "note",
        ),
        filled_path(study.room, map_room, "#e8e9dc", "#8b9984"),
        filled_path(study.sweep, map_room, "#ead3bf", COPPER),
    ]
    for main in study.mains:
        parts.append(rail(path((*main.points[::5], main.points[-1]), map_room), "#818d7b", 1.1))
    parts.extend(
        (
            rail(path((p for _, p in study.lap_route), map_room), COPPER, 2.1, dash="6 4"),
            rail(path((p for _, p in study.open_route), map_room), TEAL, 2.3),
        )
    )
    for point, letter, dx, dy in (
        (study.open_route[0][1], "L", -21, 13),
        (study.open_route[-1][1], "U", -23, 7),
    ):
        x, y = map_room(point)
        parts.extend(
            (dot(round(x), round(y), TEAL, 5), label(round(x + dx), round(y + dy), letter))
        )
    parts.extend(
        (
            label(344, 268, "Door sweep", "small", "middle"),
            label(94, 717, "L / U · open-route landings", "small"),
            rail("M 94 738 h 29", TEAL, 2.2),
            label(131, 742, "Door-clear open route", "small"),
            rail("M 325 738 h 29", COPPER, 2, dash="5 4"),
            label(363, 742, "Full-lap connection", "small"),
            rail("M 94 759 h 29", "#818d7b", 1.1),
            label(131, 763, "Accepted R13 mains", "small"),
            label(596, 151, f"What fits at a {TRIAL_GRADE_PERCENT:g}% trial grade", "heading"),
            label(596, 179, f"Each end includes a {EASEMENT_MM:g} mm vertical easement.", "note"),
            label(982, 210, "Plan run", "small", "end"),
            label(1118, 210, "Rise at trial grade", "small", "end"),
            label(1261, 210, f"Grade for {TARGET_RISE_MM:g} mm", "small", "end"),
        )
    )
    for index, (name, length) in enumerate(zip(ROUTE_NAMES, study.runs_mm, strict=True)):
        y = 236 + index * 29
        parts.extend(
            (
                rail(f"M 596 {y - 16} H 1260", LINE, 0.8),
                label(596, y, name, "note"),
                label(982, y, f"{length / 1000:.2f} m", "label", "end"),
                label(
                    1118,
                    y,
                    f"{elevation(length, length, TRIAL_GRADE_PERCENT):.0f} mm",
                    "label",
                    "end",
                ),
                label(1261, y, f"{grade_for(TARGET_RISE_MM, length):.2f}%", "label", "end"),
            )
        )
    parts.extend(
        (
            label(
                596,
                335,
                f"Open centreline stays at least {int(study.open_door_gap_mm)} mm from the door sweep in plan.",
                "small",
            ),
            label(596, 417, "Illustrative vertical profiles", "heading"),
            label(
                596,
                443,
                "Railhead height over the lower landing. Vertical scale exaggerated.",
                "note",
            ),
        )
    )
    for height in (0, 90, 180, 270):
        x, y = map_profile((0, height))
        parts.extend(
            (
                rail(f"M {x:.1f} {y:.1f} h 607", LINE, 1),
                label(round(x - 10), round(y + 4), str(height), "small", "end"),
            )
        )
    for km in (0, 5, 10, 15, 20):
        x, y = map_profile((1000 * km, 0))
        parts.append(label(round(x), round(y + 22), f"{km} m", "small", "middle"))
    for length, grade, colour, dash, dx, dy, anchor in (
        (open_mm, TRIAL_GRADE_PERCENT, TEAL, "", 12, 16, "start"),
        (lap_mm, TRIAL_GRADE_PERCENT, COPPER, "4 4", 11, -6, "start"),
        (two_lap_mm, study.two_lap_grade_percent, INK, "", -9, -13, "end"),
    ):
        stations = (length * index / 250 for index in range(251))
        samples = ((s, elevation(s, length, grade)) for s in stations)
        end_height = elevation(length, length, grade)
        x, y = map_profile((length, end_height))
        parts.extend(
            (
                rail(path(samples, map_profile), colour, 2.25, dash=dash),
                dot(round(x), round(y), colour, 4),
                label(round(x + dx), round(y + dy), f"{end_height:.0f} mm", "note", anchor),
            )
        )
    door_start, door_end = study.protected_door_run_mm
    for offset in (0, lap_mm):
        x, y = map_profile((door_start + offset, 0))
        end_x, _ = map_profile((door_end + offset, 0))
        parts.extend(
            (
                rail(f"M {x:.1f} {y - 8:.1f} H {end_x:.1f}", COPPER, 3.2),
                label(round((x + end_x) / 2), round(y - 15), "Door", "small", "middle"),
            )
        )
    parts.extend(
        (
            rail("M 620 758 h 24", TEAL, 2.1),
            label(651, 762, "Open", "small"),
            rail("M 739 758 h 24", COPPER, 2.1, dash="4 4"),
            label(770, 762, "One lap at trial grade", "small"),
            rail("M 936 758 h 24", INK, 2.1),
            label(967, 762, f"Two laps to {TARGET_RISE_MM:g} mm", "small"),
            label(
                36,
                811,
                f"New route corridor. R{CORNER_RADIUS_MM:g} corners and {WALL_OFFSET_MM:g} mm wall offset. Doorway spans and absolute railhead heights need a site check.",
                "small",
            ),
        )
    )
    return document(
        1320,
        827,
        "An incline around the room",
        "One wall run compared with a single lap and a two-tier route",
        "".join(parts),
        description="Maryport room plan and incline profiles, with the door sweep and accepted main lines.",
    )


def calculator(study: Study) -> str:
    """Generate the offline calculator from the exact same runs as the drawing."""
    rows = []
    for name, run in zip(ROUTE_NAMES, study.runs_mm, strict=True):
        achievable = elevation(run, run, TRIAL_GRADE_PERCENT)
        grade = grade_for(TARGET_RISE_MM, run)
        result = "Within grade limit" if grade <= TRIAL_GRADE_PERCENT else "Steeper than limit"
        rows.append(
            f'<tr><th scope="row">{name}</th><td>{run / 1000:.2f} m</td>'
            f"<td>{achievable:.0f} mm</td><td>{grade:.2f}%</td><td>{result}</td></tr>"
        )
    runs = json.dumps(study.runs_mm, separators=(",", ":"))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Maryport room incline calculator</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ background: #f8f5ec; color: #20342f; font: 1rem/1.55 system-ui, sans-serif; }}
  main {{ margin: 3rem auto; max-width: 58rem; padding: 0 1.25rem 2rem; }}
  h1 {{ line-height: 1.1; margin-bottom: .6rem; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 1rem; margin: 1.5rem 0 1rem; }}
  label {{ display: grid; gap: .25rem; font-weight: 650; }}
  input {{ padding: .5rem; width: 12rem; border: 1px solid #586b5f; border-radius: .25rem;
           background: #fffdf6; color: inherit; font: inherit; }}
  .table-wrap {{ overflow-x: auto; }}
  table {{ border-collapse: collapse; width: 100%; background: #fffdf6; }}
  th, td {{ padding: .6rem; border-bottom: 1px solid #c4cdbe; text-align: left; }}
  thead {{ background: #e6ebe0; }}
  td {{ white-space: nowrap; }}
  #status {{ min-height: 1.55em; }}
</style>
</head>
<body>
<main>
<h1>Maryport room incline calculator</h1>
<p>Compare three routes over the accepted {study.revision} room survey.</p>
<div class="controls">
  <label>Target rise (mm)<input id="rise" value="{TARGET_RISE_MM:g}" required type="number" min="1" step="1"></label>
  <label>Core grade limit (%)<input id="grade" value="{TRIAL_GRADE_PERCENT:g}" required type="number" min=".01" step=".01"></label>
  <label>Easement at each end (mm)<input id="ease" value="{EASEMENT_MM:g}" required type="number" min="0" step="1"></label>
</div>
<p id="status" aria-live="polite">The default trial uses a {TRIAL_GRADE_PERCENT:g}% grade limit.</p>
<div class="table-wrap">
  <table aria-label="Room incline options">
    <thead><tr><th scope="col">Route</th><th scope="col">Plan run</th>
      <th scope="col">Rise at grade limit</th><th scope="col">Grade for rise</th>
      <th scope="col">Grade test</th></tr></thead>
    <tbody id="results">
      {"".join(rows)}
    </tbody>
  </table>
</div>
<p>Linear changes of grade make the two easements together equivalent to one easement
length at the core grade. The grade test uses the unrounded result.</p>
<p>Both full-lap routes cross the door swing in plan. Stock traction, deck spacing,
door operation and the fit against the existing railway need separate checks.</p>
</main>
<script id="runs" type="application/json">{runs}</script>
<script>
const runs = JSON.parse(document.getElementById("runs").textContent);
const inputs = ["rise", "grade", "ease"].map(id => document.getElementById(id));
const rows = document.getElementById("results").rows;
const status = document.getElementById("status");

function update() {{
  if (inputs.some(input => !input.validity.valid)) {{
    status.textContent = "Enter a valid number in each field. The table shows the last valid trial.";
    return;
  }}
  const [rise, gradeLimit, easing] = inputs.map(input => input.valueAsNumber);
  for (const [index, run] of runs.entries()) {{
    const cells = rows[index].cells;
    if (easing * 2 > run) {{
      cells[2].textContent = "—";
      cells[3].textContent = "—";
      cells[4].textContent = "Easements overlap";
      continue;
    }}
    const effectiveRun = run - easing;
    const grade = 100 * rise / effectiveRun;
    cells[2].textContent = Math.round(effectiveRun * gradeLimit / 100) + " mm";
    cells[3].textContent = grade.toFixed(2) + "%";
    cells[4].textContent = grade <= gradeLimit ? "Within grade limit" : "Steeper than limit";
  }}
  status.textContent = "Comparing " + rise + " mm at a " + gradeLimit + "% grade limit.";
}}

for (const input of inputs) input.addEventListener("input", update);
update();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed assets")
    args = parser.parse_args()
    study = load_study()
    for filename, content in (
        ("room-incline.svg", drawing(study)),
        ("room-incline-calculator.html", calculator(study)),
    ):
        output = ASSETS / filename
        if args.check:
            if not output.is_file() or content != output.read_text(encoding="utf-8"):
                raise SystemExit(f"Regenerate {filename} with playbook/room_incline_study.py")
        else:
            output.write_text(content, encoding="utf-8")

    print(f"Maryport {study.revision} {study.sha256}")
    print(f"Open route door gap ≥ {study.open_door_gap_mm:.1f} mm in plan")
    for name, run in zip(ROUTE_NAMES, study.runs_mm, strict=True):
        rise = elevation(run, run, TRIAL_GRADE_PERCENT)
        print(
            f"{name}: {run:.1f} mm, {rise:.1f} mm at {TRIAL_GRADE_PERCENT:g}%, "
            f"{grade_for(TARGET_RISE_MM, run):.4f}% for {TARGET_RISE_MM:g} mm"
        )
    _, lap, two_laps = study.runs_mm
    for index in range(2):
        heights = [
            elevation(station + lap * index, two_laps, study.two_lap_grade_percent)
            for station in study.protected_door_run_mm
        ]
        print(f"Lap {index + 1} protected door band: +{heights[0]:.1f} to +{heights[1]:.1f} mm")
    print(
        f"Two-lap pitch ≥ {study.minimum_pitch_mm:.1f} mm, "
        f"with {study.minimum_pitch_mm - STACK_MM:.1f} mm nominal clearance"
    )
    for track in study.mains:
        print(f"{track.name} main: {track.fitted_mm:.1f} mm fitted, {track.fixed_mm:.1f} mm fixed")


if __name__ == "__main__":
    main()
