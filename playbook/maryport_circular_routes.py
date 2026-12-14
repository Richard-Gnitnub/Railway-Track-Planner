"""Generate the independently fed south-east circular Maryport route trials."""

from itertools import pairwise
from math import cos, pi, sin

from maryport_se_helix import (
    DEFAULTS,
    EASING,
    RADIUS,
    RAW_STAGE,
    Reference,
    check_existing_contacts,
    check_join,
    check_self,
    easing,
    extend,
    group_board,
    pt,
    rolling_down,
    sample,
    verify_upper,
    xyz_draw,
)

from railway_track_planner.geometry import Arc, Curve, Line, Pose, angle_delta

WALL_SETBACK = 50
DECK_MARGIN = 50
RISE = 270


def track_route(
    reference: Reference,
    upper: list[Curve],
    core: list[Curve],
    lower: list[Curve],
    *,
    grade: float,
    upper_hold: float,
    lower_hold: float,
) -> dict:
    """Sample a continuous, descending, independently fed cassette route."""
    room_width = max(x for x, _ in reference.features["ROOM"])
    room_depth = max(y for _, y in reference.features["ROOM"])
    curves = upper + core + lower
    for first, second in pairwise(curves):
        check_join(first, second)
    for curve in curves:
        x0, y0, x1, y1 = curve.bounds()
        if not (40 < x0 <= x1 < room_width - 40 and 40 < y0 <= y1 < room_depth - 40):
            raise ValueError("A proposed circular-helix centreline leaves the trial room setback")
        if isinstance(curve, Arc) and 1 / abs(curve.signed_curvature) < RADIUS - 1e-9:
            raise ValueError("A circular-helix approach uses a radius below R600")

    length = sum(curve.length for curve in upper)
    core_run = sum(curve.length for curve in core)
    lower_run = sum(curve.length for curve in lower)
    if abs(length - (RAW_STAGE + EASING + upper_hold)) > 1e-7 or (
        lower_run - lower[-1].length < lower_hold + EASING - 1e-7
    ):
        raise ValueError("The circular helix easing must finish clear of the staging roads")
    if abs(core_run * grade - RISE) > 1e-7:
        raise ValueError("The circular helix trial must have a 270 mm core rise")

    mouth = -DEFAULTS["mouth_below_r13_mm"]
    upper_rows = sample(
        upper,
        "upper",
        lambda s: mouth + grade * (upper_hold + EASING / 2 - easing(s - RAW_STAGE)),
        -length,
    )
    core_rows = sample(core, "core", lambda s: mouth - grade * s)
    lower_rows = sample(
        lower, "lower", lambda s: mouth - RISE - grade * rolling_down(s, lower_hold), core_run
    )
    verify_upper(upper_rows, None, reference.tracks)
    core_and_lower = core_rows + lower_rows[1:]
    return {
        "length": length,
        "mouth": mouth,
        "mouth_xy": core_rows[0].location[:2],
        "lower_mouth_xy": core_rows[-1].location[:2],
        "upper_start": upper_rows[0].location,
        "lower_stage_start": [lower[-1].start.x, lower[-1].start.y],
        "lower_stage_end": [lower[-1].end.x, lower[-1].end.y],
        "upper": xyz_draw(upper_rows),
        "core": xyz_draw(core_rows),
        "lower": xyz_draw(lower_rows),
        "board": group_board(core_and_lower, reference.board_masks),
        "upper_board": group_board(upper_rows, reference.board_masks),
        "fixed_tracks": check_existing_contacts(core_and_lower, reference.tracks),
        "local": check_self(upper_rows + core_and_lower[1:]),
    }


def ring(mouth: Pose, radius: float, turns: float) -> list[Curve]:
    # The west-facing side is traversed southbound, around an eastward centre.
    if turns % 1 not in (0, 0.5):
        raise ValueError("The circular trial supports full or half turns")
    lap = Arc(mouth, 2 * pi * radius, 1 / radius)
    check_join(lap, lap)
    curves: list[Curve] = [lap] * int(turns)
    if turns % 1:
        extend(curves, pi * radius, radius)
    return curves


def u_return(lower_mouth: Pose, *, west: bool) -> list[Curve]:
    # Bring either return up to the same y=900–2180 staging band.
    route: list[Curve] = [Line(lower_mouth, 25 if west else 50)]
    extend(route, pi * RADIUS, -RADIUS if west else RADIUS)
    extend(route, 900 - route[-1].end.y)
    extend(route, RAW_STAGE)
    return route


def east_staging(lower_mouth: Pose, shift: float, half_turn_radius: float | None) -> list[Curve]:
    """Move the northbound exit inward with tangent room between reverse curves."""
    tangent = 260
    lo, hi = 0.0, pi / 2
    for _ in range(64):
        angle = (lo + hi) / 2
        if 2 * RADIUS * (1 - cos(angle)) + tangent * sin(angle) < shift:
            lo = angle
        else:
            hi = angle
    angle = (lo + hi) / 2
    if half_turn_radius is None:
        route: list[Curve] = [Arc(lower_mouth, RADIUS * angle, 1 / RADIUS)]
    else:
        route = [Arc(lower_mouth, pi * half_turn_radius, 1 / half_turn_radius)]
        extend(route, RADIUS * angle, RADIUS)
    extend(route, tangent)
    extend(route, RADIUS * angle, -RADIUS)
    extend(route, RAW_STAGE)
    return route


def single_courses(reference: Reference) -> dict[str, dict]:
    courses = {}
    room_width = max(x for x, _ in reference.features["ROOM"])
    for radius, turns, upper_hold, note in (
        (600, 3, 300, "West staging via an R600 return. The 2.39% grade exceeds the 2% trial."),
        (
            750,
            3,
            300,
            "The lower exit follows an extra half-turn beneath the core. Two R600 curves and "
            "a 260 mm tangent shift the east staging road 230 mm towards the aisle.",
        ),
        (
            950,
            2.5,
            220,
            "The opposite lower mouth leads north. Two R600 curves and a 260 mm tangent "
            "shift the east staging road 105 mm towards the aisle.",
        ),
    ):
        deck_radius = radius + DECK_MARGIN
        cx, cy = room_width - WALL_SETBACK - deck_radius, WALL_SETBACK + deck_radius
        west = cx - radius
        mouth = pt(west, cy, -pi / 2)
        upper_length = RAW_STAGE + EASING + upper_hold
        upper: list[Curve] = [Line(pt(west, cy + upper_length, -pi / 2), upper_length)]
        core = ring(mouth, radius, turns)
        lower_mouth = core[-1].end
        expected_x, expected_heading = (west, -pi / 2) if turns == 3 else (cx + radius, pi / 2)
        if (
            abs(lower_mouth.x - expected_x) > 1e-7
            or abs(lower_mouth.y - cy) > 1e-7
            or abs(angle_delta(lower_mouth.heading, expected_heading)) > 1e-9
        ):
            raise ValueError("Circular helix lower mouth misses its expected position or bearing")
        if radius == 600:
            lower = u_return(lower_mouth, west=True)
            lower_hold = 600
        else:
            lower = east_staging(
                lower_mouth, 230 if radius == 750 else 105, radius if radius == 750 else None
            )
            lower_hold = sum(curve.length for curve in lower[:-1]) - EASING
        grade = RISE / (2 * pi * radius * turns)
        label = f"R{radius} single track"
        route = track_route(
            reference, upper, core, lower, grade=grade, upper_hold=upper_hold, lower_hold=lower_hold
        )
        courses[f"r{radius}"] = {
            "label": label,
            "centre": [cx, cy],
            "deck_radius": deck_radius,
            "inner_deck_radius": radius - DECK_MARGIN,
            "tracks": [
                {
                    "label": label,
                    "radius": radius,
                    "grade_percent": grade * 100,
                    "pitch_mm": RISE / turns,
                    "turns": turns,
                    "route": route,
                }
            ],
            "note": note,
        }
        if radius == 750:
            tight_return = track_route(
                reference,
                upper,
                core,
                u_return(lower_mouth, west=False),
                grade=grade,
                upper_hold=upper_hold,
                lower_hold=1600,
            )
            stack = DEFAULTS["stack_mm"]
            requirement = DEFAULTS["stock_mm"] + DEFAULTS["reserve_mm"]
            tight_pitch = tight_return["local"]["core/lower"]["pitch"]
            failed_margin = tight_pitch - stack - requirement
            if failed_margin >= 0:
                raise ValueError("Expected the tight R750 return to fail under the core")
            courses["r750"]["failed_return_margin_mm"] = round(failed_margin, 2)
    return courses
