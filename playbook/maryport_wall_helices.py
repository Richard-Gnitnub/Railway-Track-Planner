"""Screen the existing Maryport helix cores against the fixed R13 viewing well."""

from dataclasses import dataclass
from itertools import pairwise
from math import ceil, cos, floor, hypot, isclose, pi, sin, sqrt
from typing import NamedTuple

from maryport_se_helix import DECK_HALF, GRADE, RADIUS, RUN, XY, Reference
from maryport_se_helix_access import rectangle
from maryport_se_helix_supports import crosses, edges, inside, point_segment, separation

WALL_GAP_MM = 50
POSITION_STEP_MM = 50
STOCK_AND_ALLOWANCE_MM = 75
# A conservative rectangle strictly inside the accepted fascia, verified below.
WELL_RECT = (655, 2248, 650, 2690)


class Limits(NamedTuple):
    left: float
    right: float


class Section(NamedTuple):
    y: float
    well: Limits


class Penetration(NamedTuple):
    depth: float
    fascia: XY
    edge: XY


@dataclass(frozen=True)
class Outline:
    centre: XY
    tangent: float
    north_south: bool

    def medial(self) -> tuple[XY, XY]:
        x, y = self.centre
        half = self.tangent / 2
        if self.north_south:
            return (x, y - half), (x, y + half)
        return (x - half, y), (x + half, y)

    def section(self, y: float, radius: float) -> Limits | None:
        cx, cy = self.centre
        half_tangent = self.tangent / 2
        y_from_cap = max(0, abs(y - cy) - half_tangent) if self.north_south else abs(y - cy)
        if y_from_cap > radius:
            return None
        half_width = sqrt(radius**2 - y_from_cap**2)
        if not self.north_south:
            half_width += half_tangent
        return Limits(cx - half_width, cx + half_width)

    def points(self, radius: float) -> list[XY]:
        first, second = self.medial()
        start = pi if self.north_south else pi / 2
        return [
            (round(origin[0] + radius * cos(angle), 2), round(origin[1] + radius * sin(angle), 2))
            for half, origin in enumerate((first, second))
            for i in range(91)
            for angle in (start + pi * (half + i / 90),)
        ]


@dataclass(frozen=True)
class Core:
    key: str
    label: str
    radii: tuple[float, ...]
    pitch: float
    turns: float
    edge_margin: float = DECK_HALF
    tangent: float = 0
    north_south: bool = True
    stack: float = 12

    @property
    def outer(self) -> float:
        return max(self.radii) + self.edge_margin

    @property
    def inner(self) -> float:
        return min(self.radii) - self.edge_margin

    @property
    def footprint(self) -> tuple[float, float]:
        short = 2 * self.outer
        long = short + self.tangent
        return (short, long) if self.north_south else (long, short)

    @property
    def grades(self) -> tuple[float, ...]:
        return tuple(
            100 * self.pitch / (2 * pi * radius + 2 * self.tangent) for radius in self.radii
        )


def existing_cores() -> list[Core]:
    specs = [
        Core("r600", "R600 circle", (600,), 90, 3),
        Core("r750", "R750 circle", (750,), 90, 3),
        Core("r950", "R950 circle", (950,), 108, 2.5),
        Core("twin", "R750/R810 twin circle", (750, 810), 90, 3, edge_margin=40),
    ]
    for key, label, pitch, run in (
        ("oval90", "90 mm pitch oval", 90, RUN),
        ("oval95", "95 mm pitch original oval", 95, RUN),
        ("oval95-long", "95 mm pitch longer oval", 95, 95 / GRADE),
    ):
        for orientation, north_south in (("ns", True), ("ew", False)):
            title = f"{label} {'N–S' if north_south else 'E–W'}"
            specs.append(
                Core(
                    f"{key}-{orientation}",
                    title,
                    (RADIUS,),
                    pitch,
                    3,
                    tangent=(run - 2 * pi * RADIUS) / 2,
                    north_south=north_south,
                )
            )
    return specs


def protected_rectangle(fascia: list[XY], room: tuple[float, ...], cores: list[Core]) -> float:
    """Prove an envelope edge must enter the well for any room-contained pose."""
    west, east, south, north = WELL_RECT
    rect = rectangle(west, east, south, north)
    if not all(inside(point, fascia) for point in rect) or any(
        crosses(a, b, c, d) for a, b in edges(rect) for c, d in pairwise(fascia)
    ):
        raise ValueError("Protected rectangle left the R13 viewing well")

    # A cap centre is at least one outer radius from the room edges. For any
    # such centre, the well rectangle is within the outer radius, so it
    # contains a point inside the outer capsule. Its diagonal is longer than
    # the largest capsule, so it contains an outside point as well.
    room_west, room_east, room_south, room_north = room
    radius = min(core.outer for core in cores)
    dx = max(west - room_west - radius, room_east - radius - east, 0)
    dy = max(south - room_south - radius, room_north - radius - north, 0)
    diagonal = hypot(east - west, north - south)
    if hypot(dx, dy) >= radius or diagonal <= max(max(core.footprint) for core in cores):
        raise ValueError("Cannot prove that every helix perimeter enters the viewing well")
    return diagonal


def well_sections(fascia: list[XY]) -> list[Section]:
    """Return the accepted fascia intersections at whole-millimetre stations."""
    intersections: dict[int, list[float]] = {}
    for (x0, y0), (x1, y1) in pairwise(fascia):
        if y0 == y1:
            continue
        for y in range(ceil(min(y0, y1)), floor(max(y0, y1)) + 1):
            x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
            intersections.setdefault(y, []).append(x)
    return [
        Section(y, Limits(min(xs), max(xs)))
        for y, xs in sorted(intersections.items())
        if min(xs) < max(xs)
    ]


def inward_depth(well: Limits, extent: Limits, west_wall: bool) -> tuple[float, float, float]:
    left = max(well.left, extent.left)
    right = min(well.right, extent.right)
    if right < left:
        return (0, 0, 0)
    if west_wall:
        return (right - well.left, well.left, right)
    return (well.right - left, well.right, left)


def intrusion(
    shape: Outline, outside: float, inside_radius: float, sections: list[Section], west_wall: bool
) -> Penetration:
    """Find deepest penetration by the deck band at the sampled sections."""
    deepest = Penetration(0, (0, 0), (0, 0))
    for y, well in sections:
        outer = shape.section(y, outside)
        if outer is None:
            continue
        inner = shape.section(y, inside_radius)
        bands = (
            (outer,)
            if inner is None
            else (
                Limits(outer.left, inner.left),
                Limits(inner.right, outer.right),
            )
        )
        for band in bands:
            length, fascia_x, edge_x = inward_depth(well, band, west_wall)
            if length > deepest.depth:
                deepest = Penetration(length, (fascia_x, y), (edge_x, y))
    return deepest


def rail_intrusion(
    shape: Outline, radii: tuple[float, ...], sections: list[Section], west_wall: bool
) -> float:
    """Find deepest penetration of any centreline at the sampled sections."""
    deepest = 0.0
    for y, well in sections:
        for radius in radii:
            rail = shape.section(y, radius)
            if rail is None:
                continue
            if not shape.north_south and abs(y - shape.centre[1]) == radius:
                bands = (rail,)
            else:
                bands = (Limits(rail.left, rail.left), Limits(rail.right, rail.right))
            for band in bands:
                depth, _, _ = inward_depth(well, band, west_wall)
                deepest = max(deepest, depth)
    return deepest


def door_clearance(shape: Outline, core: Core, door: list[XY]) -> float:
    axis = shape.medial()
    closest = separation(door, axis)
    farthest = max(point_segment(point, *axis) for point in door)
    return max(0, closest - core.outer, core.inner - farthest)


def choose_pose(
    core: Core,
    wall: str,
    room: tuple[float, ...],
    sections: list[Section],
    door: list[XY],
    wall_gap: float,
) -> tuple[Outline, Penetration, float]:
    """Pick a wall-tight pose with low intrusion at nominal longitudinal stations."""
    room_west, room_east, room_south, room_north = room
    width, length = core.footprint
    west_wall = wall == "West"
    x = room_west + width / 2 + wall_gap if west_wall else room_east - width / 2 - wall_gap
    south = room_south + length / 2 + wall_gap
    north = room_north - length / 2 - wall_gap
    if south > north or width + wall_gap > room_east - room_west:
        raise ValueError(f"{core.label} extends beyond the room")

    count = floor((north - south) / POSITION_STEP_MM)
    centres = [south + i * POSITION_STEP_MM for i in range(count + 1)]
    centres.append(north)

    def score(y: float) -> tuple[bool, float, float, float]:
        shape = Outline((x, y), core.tangent, core.north_south)
        door_gap = door_clearance(shape, core, door)
        depth = intrusion(shape, core.outer, core.inner, sections, west_wall).depth
        return (door_gap == 0, depth, -door_gap, y)

    _, _, _, y = min(map(score, centres))
    shape = Outline((x, y), core.tangent, core.north_south)
    return (
        shape,
        intrusion(shape, core.outer, core.inner, sections, west_wall),
        door_clearance(shape, core, door),
    )


def case(
    core: Core, wall: str, room: tuple[float, ...], sections: list[Section], door: list[XY]
) -> dict:
    shape, edge, door_gap = choose_pose(core, wall, room, sections, door, WALL_GAP_MM)
    _, flush_edge, _ = choose_pose(core, wall, room, sections, door, 0)
    rail = rail_intrusion(shape, core.radii, sections, wall == "West")
    grade_ok = max(core.grades) <= 100 * GRADE or isclose(max(core.grades), 100 * GRADE)
    outer = shape.points(core.outer)
    inner = shape.points(core.inner)
    tracks = [
        {
            "kind": "rail",
            "label": f"R{radius:g} track centreline",
            "points": shape.points(radius),
            "closed": True,
        }
        for radius in core.radii
    ]
    width, length = core.footprint
    grade = " / ".join(f"{value:.2f}%" for value in core.grades)
    free_height = core.pitch - core.stack
    core_height = f"{free_height:g} mm with a {core.stack:g} mm deck"
    if core.key.startswith("oval90"):
        core_height += f" · {core.pitch - 8:g} mm with an 8 mm deck"
    x, y = shape.centre
    return {
        "id": f"helix-{core.key}-{wall.lower()}",
        "title": core.label,
        "family": "helix",
        "wall": wall,
        "status": "intrudes",
        "summary": (
            f"{edge.depth:.0f} mm of deck and {rail:.0f} mm of rail centreline extend into the well. "
            "This tests the helix core only. A feed and staging wholly below the R13 shelves remain unworked."
        ),
        "checks": [
            {
                "label": "Deck envelope",
                "value": f"{width:,.0f} × {length:,.0f} mm",
                "result": "review",
            },
            {
                "label": "Deck intrusion into well",
                "value": f"{edge.depth:,.0f} mm · {flush_edge.depth:,.0f} mm in the wall-contact test",
                "result": "review",
            },
            {"label": "Rail intrusion into well", "value": f"{rail:,.0f} mm", "result": "review"},
            {
                "label": "Core grade",
                "value": f"{grade} over {core.turns:g} turns · {core.pitch * core.turns:g} mm rise",
                "result": "pass" if grade_ok else "fail",
            },
            {
                "label": "Core deck spacing",
                "value": core_height,
                "result": "pass" if free_height >= STOCK_AND_ALLOWANCE_MM else "fail",
            },
            {
                "label": "Door sweep in plan",
                "value": f"{door_gap:,.0f} mm to core deck"
                if door_gap
                else "Deck overlaps leaf sweep",
                "result": "pass" if door_gap else "fail",
            },
            {
                "label": "Feed and staging",
                "value": "No connections or staging fitted in the wall footprint",
                "result": "review",
            },
        ],
        "shapes": [
            {"kind": "envelope", "label": "Outer deck edge", "points": outer, "closed": True},
            {"kind": "envelope", "label": "Inner deck edge", "points": inner, "closed": True},
            *tracks,
            {
                "kind": "intrusion",
                "label": f"{edge.depth:.0f} mm deck intrusion",
                "points": [edge.fascia, edge.edge],
                "closed": False,
            },
        ],
        "wall_gap_mm": WALL_GAP_MM,
        "pose_mm": [round(x, 3), round(y, 3)],
        "deck_intrusion_mm": round(edge.depth, 3),
        "rail_intrusion_mm": round(rail, 3),
        "flush_deck_intrusion_mm": round(flush_edge.depth, 3),
        "core_door_gap_mm": round(door_gap, 3),
        "core_grades_pct": [round(value, 3) for value in core.grades],
    }


def verify_options(options: list[dict]) -> None:
    failed_grade_cores = {"r600", "oval95-ns", "oval95-ew"}
    if len(options) != 20:
        raise ValueError("Expected every historical core at both walls and both axes for each oval")
    for option in options:
        key = option["id"].removeprefix("helix-").rsplit("-", 1)[0]
        if (max(option["core_grades_pct"]) > 100 * GRADE) != (key in failed_grade_cores):
            raise ValueError(f"Unexpected core grade result for {option['id']}")
        if not (
            option["deck_intrusion_mm"] >= option["rail_intrusion_mm"] > 0
            and option["flush_deck_intrusion_mm"] > 0
        ):
            raise ValueError(f"Missing a known rail or deck intrusion for {option['id']}")
    witness = {
        "helix-r600-west": (774, 723, 711),
        "helix-oval95-long-ns-west": (838, 788, 784),
    }
    for option in options:
        if option["id"] not in witness:
            continue
        measured = tuple(
            round(option[key])
            for key in ("deck_intrusion_mm", "rail_intrusion_mm", "flush_deck_intrusion_mm")
        )
        if measured != witness[option["id"]]:
            raise ValueError(f"Unexpected R13 fascia witness for {option['id']}")


def helix_options(reference: Reference) -> list[dict]:
    room_x, room_y = zip(*reference.features["ROOM"], strict=True)
    room = (min(room_x), max(room_x), min(room_y), max(room_y))
    fascia = reference.features["FASCIA"]
    cores = existing_cores()
    protected_rectangle(fascia, room, cores)
    sections = well_sections(fascia)
    door = reference.features["NE-DOOR-SWING"]
    options = [
        case(core, wall, room, sections, door) for wall in ("West", "East") for core in cores
    ]
    verify_options(options)
    return options
