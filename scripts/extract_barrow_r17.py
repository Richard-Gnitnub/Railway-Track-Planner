"""Emit the locked Barrow R17 native wire vertices using FreeCAD Python."""

import argparse
import json
import sys
from pathlib import Path

_WIRES = {
    "room": "Room",
    "p1": "PlatformOneRoad",
    "p2": "PlatformTwoRoad",
    "p3": "PlatformThreeRoad",
    "d1": "DMUD1",
    "d2": "DMUD2",
    "xo1": "SouthCrossover",
    "xo2": "NorthernCrossover",
    "p1_coping": "PlatformOne",
    "island": "IslandPlatform",
}


def vertices(shape) -> list[list[float]]:
    if not shape.isValid() or any(type(edge.Curve).__name__ != "Line" for edge in shape.Edges):
        raise ValueError("expected a valid wire of native line segments")
    points = [vertex.Point for vertex in shape.OrderedVertexes]
    if any(abs(point.z) > 1e-7 for point in points):
        raise ValueError("wire vertex is outside the XY plane")
    return [[float(point.x), float(point.y)] for point in points]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--freecad-lib", required=True)
    args = parser.parse_args()
    sys.path.insert(0, args.freecad_lib)
    import FreeCAD
    import Part  # noqa: F401  Native Part shapes require this import.

    model = FreeCAD.openDocument(str(args.model.resolve()))
    try:
        wires = {key: vertices(model.getObject(name).Shape) for key, name in _WIRES.items()}
    finally:
        FreeCAD.closeDocument(model.Name)
    sys.stdout.write(json.dumps(wires, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
