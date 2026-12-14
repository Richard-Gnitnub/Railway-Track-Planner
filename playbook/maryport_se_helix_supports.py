"""Plan envelopes for side bearings and posts on the longer Maryport oval."""

from itertools import pairwise
from math import cos, hypot, pi, radians, sin

type XY = tuple[float, float]
type Polygon = list[XY]
type Band = list[XY]

POST_WIDTH = 40
SHOE_WIDTH = 30
POST_RADIUS = 510
SHOE_RADIUS = 562
WALL_GAP = 50
STOCK_HALF = 27
DRAW_CHORD_ALLOWANCE = 0.25
SERVICE_SOUTH = 770
SERVICE_NORTH = 1120


def square(center: XY, width: float) -> Polygon:
    x, y = center
    half = width / 2
    return [
        (x - half, y - half),
        (x + half, y - half),
        (x + half, y + half),
        (x - half, y + half),
    ]


def edges(shape: Polygon):
    return pairwise([*shape, shape[0]])


def shoe(origin: XY, normal: XY, start: float, tip: float) -> Polygon:
    x, y = origin
    u, v = normal
    half = SHOE_WIDTH / 2
    return [
        (x + along * u - across * v, y + along * v + across * u)
        for along, across in ((start, -half), (tip, -half), (tip, half), (start, half))
    ]


def cross(a: XY, b: XY, c: XY) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def crosses(a: XY, b: XY, c: XY, d: XY) -> bool:
    if (
        max(a[0], b[0]) < min(c[0], d[0])
        or max(c[0], d[0]) < min(a[0], b[0])
        or max(a[1], b[1]) < min(c[1], d[1])
        or max(c[1], d[1]) < min(a[1], b[1])
    ):
        return False
    return cross(a, b, c) * cross(a, b, d) <= 0 and cross(c, d, a) * cross(c, d, b) <= 0


def inside(p: XY, shape: Polygon) -> bool:
    x, y = p
    return bool(
        sum(
            (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            for a, b in edges(shape)
        )
        % 2
    )


def shapes_overlap(a: Polygon, b: Polygon) -> bool:
    return (
        any(inside(point, b) for point in a)
        or any(inside(point, a) for point in b)
        or any(crosses(p, q, r, s) for p, q in edges(a) for r, s in edges(b))
    )


def point_segment(point: XY, a: XY, b: XY) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    px, py = point[0] - a[0], point[1] - a[1]
    length_squared = dx * dx + dy * dy
    param = min(1, max(0, (px * dx + py * dy) / length_squared)) if length_squared else 0
    return hypot(px - param * dx, py - param * dy)


def separation(a: Polygon, route: Band) -> float:
    distances = []
    outline = list(edges(a))
    for first, second in pairwise(route):
        if inside(first, a) or inside(second, a):
            return 0
        for p, q in outline:
            if crosses(first, second, p, q):
                return 0
            distances.extend(
                (
                    point_segment(p, first, second),
                    point_segment(q, first, second),
                    point_segment(first, p, q),
                    point_segment(second, p, q),
                )
            )
    return min(distances)


def west_fascia(fascia: Band, y: float) -> float:
    return min(
        a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
        for a, b in edges(fascia)
        if (a[1] > y) != (b[1] > y)
    )


def support_entry(
    identifier: str,
    center: XY,
    bearing: Polygon,
    routes: dict[str, Band],
    shelves: list[Polygon],
    top_z: float,
    fixed_underside: float,
) -> dict:
    footprint = square(center, POST_WIDTH)
    post_margin = min(separation(footprint, route) for route in routes.values())
    shoe_margin = min(separation(bearing, route) for route in routes.values())
    under_shelf = any(
        shapes_overlap(part, shelf) for shelf in shelves for part in (footprint, bearing)
    )
    return {
        "id": identifier,
        "center": tuple(round(value, 3) for value in center),
        "footprint": [tuple(round(value, 3) for value in point) for point in footprint],
        "shoe": [tuple(round(value, 3) for value in point) for point in bearing],
        "support_clearance_mm": round(post_margin - STOCK_HALF - DRAW_CHORD_ALLOWANCE, 2),
        "shoe_clearance_mm": round(shoe_margin - STOCK_HALF - DRAW_CHORD_ALLOWANCE, 2),
        "top_z_mm": top_z,
        "r13_clearance_mm": -fixed_underside - top_z if under_shelf else None,
        "under_r13_shelf": under_shelf,
    }


def support_study(trial: dict) -> dict:
    """Test proposed support envelopes against the fixed-R13 cassette overlay."""
    preset = trial["cassette_options"]["longer"]
    route = preset["route"]
    defaults = trial["defaults"]
    features = trial["features"]
    short, long = preset["footprint_mm"]
    room_east = max(x for x, _ in features["ROOM"])
    room_south = min(y for _, y in features["ROOM"])
    cx = room_east - WALL_GAP - short / 2
    south_y = room_south + WALL_GAP + short / 2
    north_y = south_y + long - short
    radius = short / 2 - trial["clearance_model"]["deck_half"]
    upper = route["upper"]
    first_lap = [point for point in route["core"] if point[2] < preset["core_run_mm"] / 3]
    first_lap.append(first_lap[0])
    routes = {
        name: [(point[0], point[1]) for point in line]
        for name, line in (("upper", upper), ("helix", first_lap), ("lower", route["lower"]))
    }
    shelves = [[tuple(point) for point in features[key]] for key in ("FIXED-BOARD", "NE-LIFT-OUT")]
    highest_support_top = route["mouth"] - preset["stack_mm"]

    def inboard(identifier: str, y: float, angle: float) -> dict:
        a = radians(angle)
        normal = cos(a), sin(a)
        anchor = (cx, y)
        centre = cx + normal[0] * POST_RADIUS, y + normal[1] * POST_RADIUS
        bearing = shoe(anchor, normal, POST_RADIUS, SHOE_RADIUS)
        entry = support_entry(
            identifier, centre, bearing, routes, shelves, highest_support_top, defaults["board_mm"]
        )
        mouth_y = route["mouth_xy"][1]
        to_south = mouth_y - south_y
        to_north = to_south + pi * radius + north_y - south_y
        lap = preset["core_run_mm"] / 3
        if angle == 180:
            station = (mouth_y - y) % lap
        elif angle == 0:
            station = to_south + pi * radius + y - south_y
        elif angle > 180:
            station = to_south + radius * (a - pi)
        else:
            station = to_north + radius * a
        entry["bearing_station_mm"] = round(station, 2)
        return entry

    supports = [
        inboard("H1", 730, 180),
        inboard("H2", south_y, 233),
        inboard("H3", south_y, 270),
        inboard("H4", south_y, 307),
        inboard("H5", (south_y + north_y) / 2, 0),
        inboard("H6", north_y, 53),
        inboard("H7", north_y, 127),
        inboard("H8", 1160, 180),
    ]
    lap = preset["core_run_mm"] / 3
    stations = sorted(item["bearing_station_mm"] for item in supports)
    maximum_gap = max(b - a for a, b in pairwise([*stations, stations[0] + lap]))
    deck_half = trial["clearance_model"]["deck_half"]
    inner_radius = radius - deck_half
    medial_line = ((cx, south_y), (cx, north_y))
    inner_edge_gap = min(
        inner_radius - point_segment(point, *medial_line)
        for item in supports
        for point in item["footprint"]
    )

    fascia = [tuple(point) for point in features["FASCIA"]]
    feed_supports = []
    for i, y in enumerate((1250, 1510), 1):
        anchor = (1360, y)
        bearing = shoe(anchor, (1, 0), 0, 52)
        # Trial caps stop at or below the underside of even the highest part of the upper feed.
        highest_feed_top = max(point[3] for point in upper) - preset["stack_mm"]
        support = support_entry(
            f"F{i}", anchor, bearing, routes, shelves, highest_feed_top, defaults["board_mm"]
        )
        lo, hi = y - POST_WIDTH / 2, y + POST_WIDTH / 2
        west = max(
            west_fascia(fascia, y_) for y_ in [lo, hi, *(b for _, b in fascia if lo < b < hi)]
        )
        support["aisle_west_gap_mm"] = round(anchor[0] - POST_WIDTH / 2 - west, 2)
        feed_supports.append(support)

    # A west-facing service bay inside the opening. The overlying track crosses the entrance.
    bay = [cx - 540, SERVICE_SOUTH, cx - 165, SERVICE_NORTH]
    xmin, ymin, xmax, ymax = bay
    bay_shape = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
    room = [tuple(point) for point in features["ROOM"]]
    crossing = any(
        item[key] <= 0
        for item in (*supports, *feed_supports)
        for key in ("support_clearance_mm", "shoe_clearance_mm")
    )
    bay_blocked = any(
        shapes_overlap(part, bay_shape)
        for item in supports
        for part in (item["footprint"], item["shoe"])
    )
    outside_room = any(
        not inside(point, room)
        for item in (*supports, *feed_supports)
        for key in ("footprint", "shoe")
        for point in item[key]
    )
    if (
        crossing
        or bay_blocked
        or outside_room
        or inner_edge_gap <= 0
        or SHOE_RADIUS <= inner_radius
    ):
        raise ValueError("The support concept no longer clears the route and service bay")

    # Compare a 23 mm farther-out shoe on H8, extending into the running-stock envelope.
    blocked = shoe((cx, 1160), (-1, 0), POST_RADIUS, 585)
    blocked_margin = min(separation(blocked, band) for band in routes.values()) - STOCK_HALF
    if blocked_margin >= 0:
        raise ValueError("The long bearing should foul the stock envelope")

    pair = min(route["local"].values(), key=lambda item: item["pitch"])
    available = pair["pitch"] - preset["stack_mm"]
    margin = available - defaults["stock_mm"] - defaults["reserve_mm"]
    if not 0 < margin < 8:
        raise ValueError("The 8 mm obstruction trial should fail above the limiting pass")
    return {
        "supports": supports,
        "feed_supports": feed_supports,
        "post_width_mm": POST_WIDTH,
        "shoe_width_mm": SHOE_WIDTH,
        "max_bearing_station_gap_mm": round(maximum_gap, 2),
        "min_post_gap_to_opening_edge_mm": round(inner_edge_gap, 2),
        "helix_edge_bearing_mm": round(SHOE_RADIUS - inner_radius, 2),
        "feed_edge_bearing_mm": 1412 - (route["mouth_xy"][0] - deck_half),
        "stock_half_mm": STOCK_HALF,
        "projection_allowance_mm": DRAW_CHORD_ALLOWANCE,
        "service_bay": {"bounds": bay, "opening_mm": SERVICE_NORTH - SERVICE_SOUTH},
        "critical": {
            "limiting_points": [pair["a"], pair["b"]],
            "available_mm": round(available, 2),
            "allowance_mm": defaults["reserve_mm"],
            "margin_mm": round(margin, 2),
            "extra_drop_example_mm": 8,
            "extra_drop_margin_mm": round(margin - 8, 2),
        },
        "failed_case": {
            "id": "H8 extended bearing",
            "center": supports[-1]["center"],
            "shoe": blocked,
            "clearance_mm": round(blocked_margin - DRAW_CHORD_ALLOWANCE, 2),
        },
    }
