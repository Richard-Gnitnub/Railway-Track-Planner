"""Generate the compact Moor Street goods-only lift study."""

import argparse
from dataclasses import dataclass
from itertools import pairwise
from math import pi, radians

from illustrations import ASSETS, COPPER, INK, LINE, TEAL, document, label, panel, rail

from railway_track_planner.geometry import Arc, Curve, Line, Point, Pose, angle_delta

ASSET = ASSETS / "moor-street-undercroft.svg"
LENGTH = 1480.0
DEPTH = 320.0
STAGING = 350.0
CAGE_X = 1200.0
CAGE_LENGTH = 112.0
JOINT = 1.0
END_RESERVE = 4.0
DROP = 106.0
UPPER_STACK = 13.0
WAGON = 72.0
WAGON_HEIGHT = 56.0
STOPPING = 20.0
PILOT = 90.0
CAGE_WIDTH = 52.0
BERTH_LENGTH = 106.0
BERTH_OFFSETS = (208.0, 32.0)


@dataclass(frozen=True)
class Study:
    staging: Line
    upper: tuple[Curve, ...]
    lower: tuple[Curve, ...]
    cage_y: float

    @property
    def radii(self) -> tuple[float, ...]:
        return tuple(
            1 / abs(curve.signed_curvature)
            for curve in (*self.upper, *self.lower)
            if isinstance(curve, Arc)
        )


def make_study() -> Study:
    angle = radians(10)
    staging = Line(Pose(Point(26, 74), angle), STAGING)
    approach = Arc(staging.end, 3200 * angle, -1 / 3200)
    cage_y = approach.end.y
    landing = Line(approach.end, CAGE_X - JOINT - approach.end.x)
    unload = Line(Pose(Point(CAGE_X - JOINT, cage_y), pi), 165)
    shed_curve = Arc(unload.end, 3300 * radians(8), 1 / 3300)
    shed = Line(shed_curve.end, 350)
    return Study(staging, (approach, landing), (unload, shed_curve, shed), cage_y)


def can_open_mouth(
    road_height: float,
    cage_height: float | None,
    *,
    locked: bool,
    authorised: bool,
    receiving_path_clear: bool,
) -> bool:
    return locked and authorised and receiving_path_clear and cage_height == road_height


def can_lower(load_mm: float, *, wagon_only: bool, secured: bool, landings_protected: bool) -> bool:
    return (
        wagon_only
        and secured
        and landings_protected
        and 0 < load_mm <= CAGE_LENGTH - 2 * END_RESERVE - STOPPING
    )


def can_spot_far(*, near_occupied: bool, far_occupied: bool) -> bool:
    return not (near_occupied or far_occupied)


def verify(study: Study) -> None:
    if not (
        DEPTH < 600
        and min(study.radii) >= 500
        and STAGING >= PILOT + 2 * WAGON + STOPPING
        and BERTH_LENGTH >= WAGON + STOPPING
        and DROP - UPPER_STACK > WAGON_HEIGHT
    ):
        raise ValueError("Undercroft fails its depth, radius, stock or vertical capacity")

    for route in ((study.staging, *study.upper), study.lower):
        for first, second in pairwise(route):
            if (
                first.end.point.distance_to(second.start.point) > 1e-8
                or abs(angle_delta(first.end.heading, second.start.heading)) > 1e-8
            ):
                raise ValueError("A fixed route joint fails its tangent or position")
        for curve in route:
            x0, y0, x1, y1 = curve.bounds()
            if not (20 <= x0 <= x1 <= LENGTH - 20 and 25 <= y0 <= y1 <= DEPTH - 25):
                raise ValueError("A fixed rail falls outside the reserved edge margins")

    for pose, bearing in ((study.upper[-1].end, 0), (study.lower[0].start, pi)):
        if (
            pose.point.distance_to(Point(CAGE_X - JOINT, study.cage_y)) > 1e-8
            or abs(angle_delta(pose.heading, bearing)) > 1e-8
        ):
            raise ValueError("Lift rail fails position or tangent at a fixed mouth")
    if (
        CAGE_X + CAGE_LENGTH + 25 >= LENGTH
        or min(study.cage_y, DEPTH - study.cage_y) < CAGE_WIDTH / 2 + 25
    ):
        raise ValueError("Lift frame does not fit the plan envelope")

    near, far = BERTH_OFFSETS[1], BERTH_OFFSETS[0]
    if not (near + BERTH_LENGTH <= far and far + BERTH_LENGTH < study.lower[-1].length):
        raise ValueError("The lower spots overlap or extend beyond the straight")

    open_options = dict(locked=True, authorised=True, receiving_path_clear=True)
    for destination in (0, -DROP):
        if not can_open_mouth(destination, destination, **open_options):
            raise ValueError("The locked lift cannot serve its assigned landing")
    if any(
        (
            can_open_mouth(0, -DROP, **open_options),
            can_open_mouth(0, None, **open_options),
            can_open_mouth(0, 0, **(open_options | {"locked": False})),
            can_open_mouth(0, 0, **(open_options | {"authorised": False})),
            can_open_mouth(-DROP, -DROP, **(open_options | {"receiving_path_clear": False})),
        )
    ):
        raise ValueError("An unsafe lift movement is available")

    transfer_options = dict(wagon_only=True, secured=True, landings_protected=True)
    if not can_lower(WAGON, **transfer_options):
        raise ValueError("Trial wagon cannot transfer")
    if any(
        (
            can_lower(90, **transfer_options),
            can_lower(2 * WAGON, **transfer_options),
            can_lower(WAGON, **(transfer_options | {"secured": False})),
            can_lower(WAGON, **(transfer_options | {"wagon_only": False})),
            can_lower(WAGON, **(transfer_options | {"landings_protected": False})),
        )
    ):
        raise ValueError("A forbidden lift load can transfer")
    if not (
        can_spot_far(near_occupied=False, far_occupied=False)
        and not can_spot_far(near_occupied=True, far_occupied=False)
        and not can_spot_far(near_occupied=False, far_occupied=True)
    ):
        raise ValueError("The far spot fails its access check")


def plan_panel(study: Study, top: int, *, lower: bool) -> str:
    scale = 0.70
    left, floor = 67, top + 322

    def project(point: Point) -> tuple[float, float]:
        return left + scale * point.x, floor - scale * point.y

    def trace(curve: Curve, colour: str, *, dash: str = "") -> str:
        points = (project(point) for point in curve.sample(16))
        path = "M " + " L ".join(f"{x:.2f} {y:.2f}" for x, y in points)
        return rail(path, colour, 3, dash=dash)

    def note(x: float, y: float, text: str) -> str:
        px, py = project(Point(x, y))
        return label(round(px), round(py), text, "note", "middle")

    heading = "Lower level · shed undercroft" if lower else "Upper level · goods yard"
    colour = COPPER if lower else TEAL
    track = study.lower if lower else study.upper
    cx, cy = project(Point(CAGE_X, study.cage_y))
    frame_y = cy - scale * CAGE_WIDTH / 2
    rect = (
        f'<rect x="{cx:.1f}" y="{frame_y:.1f}" width="{scale * CAGE_LENGTH:.1f}" '
        f'height="{scale * CAGE_WIDTH:.1f}" rx="4" fill="#e3e9dc" stroke="{colour}"/>'
    )
    parts = [
        panel(36, top, 1118, 350),
        label(59, top + 39, heading, "heading"),
        label(1127, top + 39, "Same scale and lift datum on both plans", "small", "end"),
        f'<rect x="{left}" y="{floor - scale * DEPTH:.1f}" width="{scale * LENGTH:.1f}" '
        f'height="{scale * DEPTH:.1f}" rx="6" fill="#f0efe6" stroke="{LINE}"/>',
        rect,
        *(trace(curve, colour) for curve in track),
        rail(f"M {cx:.1f} {cy:.1f} h {scale * CAGE_LENGTH:.1f}", colour, 2.4),
        rail(f"M {cx + scale * (CAGE_LENGTH - 4):.1f} {cy - 6:.1f} v 12", INK, 2.1),
        note(CAGE_X + CAGE_LENGTH / 2, study.cage_y + 49, "Lift C"),
    ]
    if lower:
        shed = study.lower[-1]
        for offset, name in zip(BERTH_OFFSETS, ("Far spot", "Near spot"), strict=True):
            start = shed.pose_at(offset)
            parts.append(trace(Line(start, BERTH_LENGTH), "#c8a280"))
            centre = shed.pose_at(offset + BERTH_LENGTH / 2).point
            parts.append(note(centre.x, centre.y + 42, name))
        parts.extend(
            (
                note(910, 227, "Capstan road"),
                note(707, 62, "Open fascia and removable roof"),
            )
        )
    else:
        parts.extend(
            (
                trace(study.staging, INK, dash="5 4"),
                note(188, 65, "350 mm staging"),
                note(784, 221, "R3,200 approach"),
                note(1064, 138, "Receiving road"),
            )
        )
    scale_y = floor - 18
    parts.extend(
        (
            rail(f"M 86 {scale_y} h 140 M 86 {scale_y - 4} v 8 M 226 {scale_y - 4} v 8", INK, 1),
            label(237, scale_y + 4, "200 mm", "small"),
            label(1127, top + 336, "1,480 × 320 mm shared footprint", "small", "end"),
        )
    )
    return "".join(parts)


def section(top: int) -> str:
    return "".join(
        (
            panel(36, top, 1118, 224),
            label(59, top + 38, "Section at the lift", "heading"),
            label(59, top + 65, "Two indexed landings", "note"),
            rail(f"M 319 {top + 80} h 135 M 319 {top + 175} h 135", INK, 2.7),
            rail(f"M 456 {top + 80} h 125", TEAL, 3),
            rail(f"M 456 {top + 175} h 125", COPPER, 3, dash="6 4"),
            rail(f"M 456 {top + 73} V {top + 183} M 581 {top + 73} V {top + 183}", LINE, 1.5),
            rail(f"M 600 {top + 80} V {top + 175}", INK, 1.1),
            label(617, top + 133, "106 mm railhead drop"),
            label(319, top + 104, "Yard (+0)", "small"),
            label(319, top + 199, "Shed (−106 mm)", "small"),
            label(844, top + 92, "104 mm clear cage", "label"),
            label(844, top + 123, "72 mm test wagon + 20 mm stopping", "small"),
            label(844, top + 153, "93 mm nominal beneath upper deck", "small"),
        )
    )


def render(study: Study) -> str:
    return document(
        1190,
        1098,
        "Moor Street · one-wagon undercroft",
        "Compact goods-only model · 00-BF · 320 mm all-in depth",
        plan_panel(study, 111, lower=False) + plan_panel(study, 476, lower=True) + section(856),
        description=(
            "Goods-only adaptation of Birmingham Moor Street on a double-deck 1480 by "
            "320 millimetre board. The upper receiving road and the lower covered shed "
            "share a single wagon lift with 106 millimetres of vertical travel."
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed SVG")
    args = parser.parse_args()
    study = make_study()
    verify(study)
    drawing = render(study)
    if args.check:
        if not ASSET.is_file() or ASSET.read_text(encoding="utf-8") != drawing:
            parser.exit(1, f"Stale asset: {ASSET.name}\n")
    else:
        ASSET.write_text(drawing, encoding="utf-8")


if __name__ == "__main__":
    main()
