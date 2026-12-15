"""Locate the labelled R13 plan's centreline radii in model millimetres.

The archive supplies the main curves, pointwork metrics and yard design radii.
The platform and siding circle fits and approximate local minima follow the
two-sheet R13 plan. Anchors identify sections, not exact curvature extrema.
"""

from pathlib import Path

from railway_track_planner.maryport_xo3 import ARCHIVE_NAME, read_release

ARCHIVE = Path(__file__).resolve().parents[1] / "layouts/maryport/historical-xo3" / ARCHIVE_NAME


def _section(
    slug: str,
    label: str,
    kind: str,
    radius: float | None,
    anchor: tuple[float, float],
    note: str,
) -> dict:
    return {
        "id": slug,
        "label": label,
        "kind": kind,
        "radius": round(radius, 1) if radius is not None else None,
        "anchor": list(anchor),
        "note": note,
    }


def _main(metrics: dict, road: str, side: str, height: float) -> list[dict]:
    south, north = metrics["west_broad"][side]
    lead = metrics[f"west_{road}"]["min_radius_mm"]
    ne, se = metrics["ne"], metrics["se"]
    south_y = se[f"{road}_turn_end_mm"][1]
    east_x = se[f"{road}_turn_start_mm"][0]
    se_ease = se["up_easement_length_each_mm"] if road == "up" else se["easement_mm"]
    if road == "up":
        lead_x, lead_y = 812, 280
        bend_x, bend_y = 599, 401
        west_x = 277.5
        ne_anchor, se_anchor = (2317, 2930), (2317, 451)
    else:
        lead_x, lead_y = 949, 188
        bend_x, bend_y = 585, 342
        west_x = 222.5
        ne_anchor, se_anchor = (2378, 2961), (2356, 401)

    lead_note = "Variable radius between the straight and the west return."
    return [
        _section(
            f"{road}-sw-lead",
            "South-west lead",
            "minimum",
            lead,
            (lead_x, lead_y),
            lead_note,
        ),
        _section(
            f"{road}-sw",
            "South-west return",
            "arc",
            south["tight_radius_mm"],
            (bend_x, bend_y),
            f"{south['travel_length_mm']:.0f} mm blend into the broad curve.",
        ),
        _section(
            f"{road}-west",
            "West broad curve",
            "arc",
            south["broad_radius_mm"],
            (west_x, height / 2),
            "The broad arc runs alongside Maryport station.",
        ),
        _section(
            f"{road}-nw",
            "North-west return",
            "arc",
            north["tight_radius_mm"],
            (bend_x, height - bend_y),
            f"{north['travel_length_mm']:.0f} mm blend from the broad curve.",
        ),
        _section(
            f"{road}-nw-lead",
            "North-west lead",
            "minimum",
            lead,
            (lead_x, height - lead_y),
            lead_note,
        ),
        _section(
            f"{road}-north",
            "North straight",
            "straight",
            None,
            (1450, height - south_y),
            "The north-east lift-out starts on this straight.",
        ),
        _section(
            f"{road}-ne",
            "North-east return",
            "arc",
            ne[f"{road}_radius_mm"],
            ne_anchor,
            f"{ne['easement_mm']:g} mm easements. Part of this return crosses the lift-out.",
        ),
        _section(
            f"{road}-east",
            "East straight",
            "straight",
            None,
            (east_x, height / 2),
            f"The mains run parallel at {metrics['east_centres_mm']:g} mm centres.",
        ),
        _section(
            f"{road}-se",
            "South-east return",
            "arc",
            se[f"{road}_radius_mm"],
            se_anchor,
            f"{se_ease:g} mm easements at both ends of the arc.",
        ),
        _section(
            f"{road}-south",
            "South straight",
            "straight",
            None,
            (1350, south_y),
            f"The mains run parallel at {metrics['south_centres_mm']:g} mm centres.",
        ),
    ]


def _main_crossover(metrics: dict, name: str, height: float) -> list[dict]:
    """XO2 is an exact north–south reflection of the Workington crossover."""
    branch = metrics["native_b13"]

    def position(x: float, y: float) -> tuple[float, float]:
        return x, height - y if name == "xo2" else y

    return [
        _section(
            f"{name}-outer",
            "Down turnout",
            "minimum",
            metrics["plan_min_route_radius_mm"],
            position(598, 349),
            "The outer C10.25 branch has the tightest recorded curve here.",
        ),
        _section(
            f"{name}-link",
            "Crossover connector",
            "minimum",
            branch["connector_min_radius_mm"],
            position(685, 304),
            "The connector links two turnouts of the same hand.",
        ),
        _section(
            f"{name}-inner",
            "Up turnout",
            "minimum",
            branch["branch_min_radius_mm"],
            position(808, 262),
            "The inner branch follows the REA B13 turnout.",
        ),
    ]


def radius_schedule() -> dict[str, list[dict]]:
    """Return sections in stored route order, with the R13 south-west room origin."""
    release = read_release(ARCHIVE)
    source = release.closer
    metrics, report = source["metrics"], release.reference_report
    height = source["room_mm"][1]
    siding = metrics["siding_min_radius_mm"]
    tangent_start, tangent_end = source["yard_tangent_and_headshunt"][:2]
    tangent_length = tangent_end[0] - tangent_start[0]
    platform_branch = (
        "Approximate REA B7 branch minimum, excluding the short toe sampling artefact."
    )
    platform_link = "The variable connector links the turnout to the platform arc."
    return {
        "UP": _main(metrics, "up", "inner", height),
        "DOWN": _main(metrics, "down", "outer", height),
        "PLATFORM-LINE": [
            _section("platform-south", "T1 branch", "estimate", 790, (338, 649), platform_branch),
            _section(
                "platform-south-link", "South connector", "estimate", 656, (212, 976), platform_link
            ),
            _section(
                "platform-west",
                "Platform arc",
                "arc",
                5610,
                (167.5, height / 2),
                "Circle fitted through the accepted platform centreline.",
            ),
            _section(
                "platform-north-link",
                "North connector",
                "estimate",
                656,
                (212, height - 976),
                platform_link,
            ),
            _section(
                "platform-north", "T2 branch", "estimate", 790, (338, height - 649), platform_branch
            ),
        ],
        "GOODS-SIDING": [
            _section(
                "goods-feed",
                "Shared headshunt feed",
                "estimate",
                667.8,
                (1094, 295),
                "The curved feed runs from the XO3 yard toe to the goods siding straight.",
            ),
            _section(
                "goods-lead",
                "Goods lead",
                "minimum",
                siding,
                (740, 446),
                "The lead tightens towards the south arc.",
            ),
            _section(
                "goods-south",
                "South arc",
                "arc",
                siding,
                (542, 645),
                "The south arc opens out into the broad west curve.",
            ),
            _section(
                "goods-west",
                "West broad curve",
                "arc",
                5380,
                (397.5, height / 2),
                "Circle fitted through the accepted siding centreline towards the buffer stop.",
            ),
        ],
        "YARD-TANGENT": [
            _section(
                "yard-straight",
                "Goods siding straight",
                "straight",
                None,
                (1480, 285),
                f"The straight runs {tangent_length:.1f} mm to the start of the headshunt.",
            ),
        ],
        "HEADSHUNT": [
            _section(
                "headshunt-straight",
                "Entry straight",
                "straight",
                None,
                (1730, 285),
                "A short tangent carries on from the goods siding straight.",
            ),
            _section(
                "headshunt-end",
                "Buffer approach",
                "arc",
                source["headshunt_minimum_radius_mm"],
                (1940, 310),
                f"A {source['headshunt_easement_mm']:g} mm easement leads into the final arc.",
            ),
        ],
        "XO1": _main_crossover(metrics, "xo1", height),
        "XO2": _main_crossover(metrics, "xo2", height),
        # Approximate segment minima in the labelled plan include the cubic knots.
        # The archived sampling grid and verified bound apply to the entire alignment.
        "XO3": [
            _section(
                "xo3-main",
                "Up turnout",
                "estimate",
                779.4,
                (1433, 235),
                "The nominal Up branch curves towards the goods siding.",
            ),
            _section(
                "xo3-link",
                "Crossover connector",
                "estimate",
                652.2,
                (1144, 265),
                f"The whole XO3 curve has a sampled minimum of R{report['min_sampled_analytic_radius_mm']:.3f} "
                f"and a conservative lower bound of R{report['guaranteed_radius_lower_bound_mm']:.3f}.",
            ),
            _section(
                "xo3-yard-end",
                "Yard turnout",
                "estimate",
                682.7,
                (1114, 273),
                "The R13 curve continues to the goods siding without reversing curvature.",
            ),
        ],
    }
