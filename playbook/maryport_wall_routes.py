"""Generate the side-wall transfer comparison on accepted Maryport R13."""

import argparse
import json
from pathlib import Path

from maryport_class37_double import double_option
from maryport_class37_drawing import class37_coast_svg
from maryport_class37_north_drawing import class37_north_wall_svg
from maryport_class37_north_wall import north_wall_option
from maryport_class37_scene import add_scenic_preview
from maryport_class37_single import single_option
from maryport_coastal_shelf import coastal_shelf_options
from maryport_coastal_shelf_drawing import coastal_shelf_svg
from maryport_east_lift_connection import existing_insert, inline_connection, short_ramp
from maryport_east_lift_headshunt import headshunt_connection
from maryport_se_helix import R13_SHA256, accepted_reference, compact
from maryport_wall_elevators import elevator_options
from maryport_wall_helices import helix_options
from maryport_wall_routes_drawing import comparison_svg, east_lift_svg

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "maryport_wall_routes_viewer.html"
ASSETS = HERE / "assets"
FEATURES = ("ROOM", "FIXED-BOARD", "NE-LIFT-OUT", "NE-DOOR-SWING", "FASCIA")


def build_study() -> dict:
    reference = accepted_reference()
    connections = [
        headshunt_connection(reference),
        inline_connection(reference),
        short_ramp(reference),
        existing_insert(reference),
    ]
    options = [
        add_scenic_preview(north_wall_option(reference)),
        add_scenic_preview(double_option(reference)),
        add_scenic_preview(single_option(reference)),
        *coastal_shelf_options(reference),
        *connections,
        *elevator_options(reference),
        *helix_options(reference),
    ]
    if len({option["id"] for option in options}) != len(options):
        raise ValueError("Wall-route options must have distinct IDs")
    return {
        "source": R13_SHA256,
        "features": {name: compact(reference.features[name]) for name in FEATURES},
        "tracks": {name: compact(points) for name, points in reference.tracks.items()},
        "options": options,
    }


def checker_html(study: dict) -> str:
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count("@DATA@") != 1:
        raise ValueError("The wall-route checker requires one data placeholder")
    payload = json.dumps(study, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return template.replace("@DATA@", payload.replace("<", r"\u003c"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed study assets")
    args = parser.parse_args()
    study = build_study()
    for name, content in (
        ("maryport-wall-routes.html", checker_html(study)),
        ("maryport-wall-routes.svg", comparison_svg(study)),
        ("maryport-east-lift-r13.svg", east_lift_svg(study)),
        ("maryport-coastal-shelf.svg", coastal_shelf_svg(study, single=False)),
        ("maryport-coastal-single.svg", coastal_shelf_svg(study, single=True)),
        ("maryport-class37-coast.svg", class37_coast_svg(study)),
        ("maryport-class37-north-wall.svg", class37_north_wall_svg(study)),
    ):
        output = ASSETS / name
        if args.check:
            if not output.is_file() or output.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with playbook/maryport_wall_routes.py")
        else:
            output.write_text(content, encoding="utf-8")

    print(f"Maryport R13 {study['source']}")
    for option in study["options"]:
        print(f"  {option['title']}: {option['status']}")


if __name__ == "__main__":
    main()
