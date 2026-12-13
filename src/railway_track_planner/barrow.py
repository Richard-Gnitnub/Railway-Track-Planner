"""Read and verify the immutable Barrow R17 native source package."""

import argparse
from hashlib import sha256
from io import BytesIO
from json import dumps, loads
from pathlib import Path
from zipfile import ZipFile

from .model import Layout, Profile, Rules
from .sampled import fixed_feature, fixed_track

ARCHIVE_NAME = "Barrow_R17_Approved_Baseline.zip"
ARCHIVE_SHA256 = "1417ba5d0058821e8e4a551dc662ce5e8ce7160af4925f058e2948be2652c999"
_ROOT = "Barrow_R17_Approved_Baseline"


def audit_r17(archive: Path) -> dict:
    """Verify the container and member hashes and read Barrow-only design values."""
    data = archive.read_bytes()
    if sha256(data).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("Barrow R17 source archive fingerprint changed")
    with ZipFile(BytesIO(data)) as package:
        lock = loads(package.read(f"{_ROOT}/R17_Lock.json"))
        for name, expected in lock["files"].items():
            if sha256(package.read(f"{_ROOT}/{name}")).hexdigest() != expected:
                raise ValueError(f"Barrow R17 source member fingerprint changed: {name}")
    return lock


_EXTRACTED_WIRES = "r17-wires.json"
_TRACKS = (
    ("P1", "p1", "plain_line", "Platform 1 road"),
    ("P2", "p2", "plain_line", "Platform 2 road"),
    ("P3", "p3", "siding", "Platform 3 bay road"),
    ("D1", "d1", "siding", "DMU siding D1"),
    ("D2", "d2", "siding", "DMU siding D2"),
    ("XO1", "xo1", "crossover", "South crossover XO1"),
    ("XO2", "xo2", "crossover", "North crossover XO2"),
)


def import_r17(directory: Path) -> Layout:
    """Project fixed native wire vertices without assuming turnout connectivity."""
    lock = audit_r17(directory / ARCHIVE_NAME)
    data = (directory / _EXTRACTED_WIRES).read_bytes()
    if sha256(data).hexdigest() != lock["ordered_wire_sha256"]:
        raise ValueError("Barrow R17 ordered native wire fingerprint changed")
    wires = loads(data)
    tracks = tuple(
        fixed_track(identity, kind, label, wires[key]) for identity, key, kind, label in _TRACKS
    )
    features = (
        fixed_feature("ROOM", "room", "Room", wires["room"]),
        fixed_feature("P1-COPING", "platform", "Platform 1 coping", wires["p1_coping"]),
        fixed_feature("ISLAND", "platform", "Island platform", wires["island"]),
    ) + tuple(
        fixed_feature(identity.upper(), "marker", identity.replace("_", " ").upper(), [xy])
        for identity, xy in sorted(lock["datums_mm"].items())
    )
    minimum_pointwork_radius = min(
        value for name, value in lock["properties"].items() if name.endswith("_radius")
    )
    return Layout(
        "barrow",
        "R17",
        "Barrow-in-Furness native alignment and pointwork survey",
        Profile("OO", 76.2, 16.5),
        Rules(0.01, 0.002, 0.00001, minimum_pointwork_radius, 0.0, 2.0),
        tracks,
        (),
        features,
        (),
        (),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="directory with the native archive and extraction"
    )
    parser.add_argument("--layout", action="store_true", help="emit the fixed planning model")
    args = parser.parse_args()
    result = (
        import_r17(args.source).as_dict() if args.layout else audit_r17(args.source / ARCHIVE_NAME)
    )
    print(dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
