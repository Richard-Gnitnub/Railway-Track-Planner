"""Deterministic SVG and PNG drawings derived from canonical track and features."""

from __future__ import annotations

from collections import defaultdict
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageDraw, PngImagePlugin

from .geometry import Point
from .model import Layout, TrackRoute
from .storage import layout_hash, write_bytes

type Frame = tuple[float, float, float, float]
type Drawing = tuple[str, str, str, str, tuple[Point, ...]]

COLOURS = {
    "track": "#182d36",
    "room": "#768890",
    "baseboard": "#64748b",
    "features": "#527767",
    "route": "#275e9b",
    "change": "#9c440d",
    "diagnostics": "#b42344",
    "dimensions": "#445b73",
}
PAD = 22.0


def _on_route(route: TrackRoute, distance: float) -> Point:
    for curve in route.curves:
        if distance <= curve.length:
            return curve.pose_at(max(0.0, distance)).point
        distance -= curve.length
    return route.curves[-1].end.point


def _drawings(layout: Layout, movement_id: str | None = None) -> list[Drawing]:
    result = []
    routes = {route.id: route for element in layout.elements for route in element.routes}
    for element in sorted(layout.elements, key=lambda item: item.id):
        status = "adjustable" if element.adjustable else "locked"
        for route in sorted(element.routes, key=lambda item: item.id):
            for curve in route.curves:
                result.append(("track", element.id, status, element.label, curve.sample()))
                if curve.has_analytic_curvature:
                    values = (curve.curvature_at(0), curve.curvature_at(curve.length))
                    maximum = max(map(abs, values))
                    if maximum >= 0.95 / layout.rules.min_radius_mm or min(values) < 0 < max(
                        values
                    ):
                        result.append(
                            (
                                "diagnostics",
                                element.id,
                                status,
                                f"{element.label} · R ≥ {1 / maximum:.1f} mm",
                                curve.sample(),
                            )
                        )
    for feature in sorted(layout.features, key=lambda item: item.id):
        status = "adjustable" if feature.adjustable else "locked"
        points = feature.points
        layer = {"room": "room", "seam": "baseboard", "baseboard": "baseboard"}.get(
            feature.kind, "features"
        )
        if feature.kind in ("room", "baseboard", "obstacle") and len(points) >= 3:
            points = (*points, points[0])
        if feature.usable_mm and feature.route in routes:
            a, b = feature.usable_mm
            route = routes[feature.route]
            count = max(1, int((b - a) / 5))
            points = tuple(
                _on_route(route, a + (b - a) * index / count) for index in range(count + 1)
            )
            midpoint = points[len(points) // 2]
            result.append(("dimensions", feature.id, status, f"{b - a:g} mm usable", (midpoint,)))
        if points:
            result.append((layer, feature.id, status, feature.label, points))
    for movement in sorted(layout.movements, key=lambda item: item.id):
        if movement_id and movement.id != movement_id:
            continue
        for step in movement.steps:
            if step.route in routes:
                curves = routes[step.route].curves
                points = tuple(point for curve in curves for point in curve.sample())
                if not step.forward:
                    points = points[::-1]
                result.append(("route", movement.id, "locked", movement.kind, points))
    return result


def frame_for(*layouts: Layout, focus: frozenset[str] = frozenset()) -> Frame:
    points = [
        point
        for layout in layouts
        for layer, identity, _, _, positions in _drawings(layout)
        if (identity in focus if focus else layer not in ("route", "dimensions", "diagnostics"))
        for point in positions
    ]
    if not points:
        return 0.0, 0.0, 100.0, 100.0
    return (
        min(p.x for p in points) - PAD,
        min(-p.y for p in points) - PAD,
        max(p.x for p in points) + PAD,
        max(-p.y for p in points) + PAD,
    )


def _view(frame: Frame) -> tuple[float, float, float, float]:
    x, y, right, bottom = frame
    return x, y, right - x, bottom - y


def svg(
    layout: Layout,
    *,
    frame: Frame | None = None,
    changed: frozenset[str] = frozenset(),
    movement_id: str | None = None,
) -> str:
    frame = frame or frame_for(layout)
    x, y, width, height = _view(frame)
    view = " ".join(f"{value:.6f}" for value in (x, y, width, height))
    root = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "viewBox": view,
            "width": f"{width:.6f}mm",
            "height": f"{height:.6f}mm",
            "data-layout": layout.id,
            "data-revision": layout.revision,
            "data-source-sha256": layout_hash(layout),
            "role": "img",
        },
    )
    ET.SubElement(root, "title").text = f"{layout.id} · {layout.revision} · nominal centreline"
    ET.SubElement(
        root,
        "rect",
        {"x": str(x), "y": str(y), "width": str(width), "height": str(height), "fill": "#f9f8f3"},
    )
    drawings = defaultdict(list)
    for drawing in _drawings(layout, movement_id):
        drawings[drawing[0]].append(drawing)
    for name in ("room", "baseboard", "features", "track", "route", "diagnostics", "dimensions"):
        group = ET.SubElement(root, "g", {"data-layer": name, "aria-label": name.title()})
        if name in ("route", "diagnostics", "dimensions") and not (name == "route" and movement_id):
            group.set("visibility", "hidden")
        labelled = set()
        annotations = (
            ET.SubElement(group, "g", {"data-layer": "labels"})
            if name in ("room", "baseboard", "features", "track", "dimensions", "diagnostics")
            else None
        )
        for _, identity, status, label, points in drawings[name]:
            colour = COLOURS["change" if identity in changed else name]
            attributes = {
                "data-id": identity,
                "data-status": status,
                "stroke": colour,
                "stroke-width": "3" if identity in changed or name == "route" else "1.6",
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
                "fill": "none",
            }
            if identity in changed:
                attributes["data-changed"] = "true"
            if name == "baseboard":
                attributes["stroke-dasharray"] = "7 5"
            if len(points) == 1 and name != "dimensions":
                ET.SubElement(
                    group,
                    "circle",
                    attributes
                    | {
                        "cx": str(points[0].x),
                        "cy": str(-points[0].y),
                        "r": "3.5",
                    },
                )
            if len(points) > 1:
                ET.SubElement(
                    group,
                    "polyline",
                    attributes
                    | {
                        "points": " ".join(f"{point.x:.6f},{-point.y:.6f}" for point in points),
                    },
                )
            if name == "route" and len(points) > 1:
                tip = len(points) // 2
                end, previous = points[tip], points[tip - 1]
                distance = end.distance_to(previous)
                if distance:
                    dx, dy = (end.x - previous.x) / distance, (end.y - previous.y) / distance
                    arrow = (
                        Point(end.x - 9 * dx + 4 * dy, end.y - 9 * dy - 4 * dx),
                        end,
                        Point(end.x - 9 * dx - 4 * dy, end.y - 9 * dy + 4 * dx),
                    )
                    ET.SubElement(
                        group,
                        "polyline",
                        attributes
                        | {
                            "points": " ".join(f"{point.x:.6f},{-point.y:.6f}" for point in arrow),
                        },
                    )
            if annotations is not None and identity not in labelled:
                labelled.add(identity)
                point = points[len(points) // 2]
                offset = 14 if name == "dimensions" else -8
                if name == "room":
                    point = Point(min(p.x for p in points), max(p.y for p in points))
                    offset = 13
                ET.SubElement(
                    annotations,
                    "text",
                    {
                        "x": f"{point.x + 4:.6f}",
                        "y": f"{-point.y + offset:.6f}",
                        "fill": colour,
                        "font-size": "9",
                        "font-family": "sans-serif",
                        "data-id": identity,
                        "data-status": status,
                    }
                    | ({"data-changed": "true"} if identity in changed else {}),
                ).text = label
    ET.SubElement(
        root,
        "text",
        {
            "x": str(x + 8),
            "y": str(y + height - 8),
            "fill": "#182d36",
            "font-size": "9",
            "font-family": "sans-serif",
        },
    ).text = f"{layout.id} · {layout.revision} · model mm"
    return ET.tostring(root, encoding="unicode") + "\n"


def png(
    layout: Layout,
    *,
    frame: Frame | None = None,
    changed: frozenset[str] = frozenset(),
    movement_id: str | None = None,
) -> bytes:
    frame = frame or frame_for(layout)
    x, y, width, height = _view(frame)
    factor = min(3.0, 1600 / max(width, height))
    image = Image.new("RGB", (round(width * factor), round(height * factor)), "#f9f8f3")
    draw = ImageDraw.Draw(image)
    labels = set()
    for layer, identity, _, label, points in _drawings(layout, movement_id):
        if layer in ("diagnostics", "dimensions") or (layer == "route" and not movement_id):
            continue
        colour = COLOURS["change" if identity in changed else layer]
        pixels = [((point.x - x) * factor, (-point.y - y) * factor) for point in points]
        if len(pixels) == 1:
            px, py = pixels[0]
            draw.ellipse((px - 3, py - 3, px + 3, py + 3), outline=colour, width=2)
        else:
            draw.line(
                pixels,
                fill=colour,
                width=max(1, round(factor * (3 if identity in changed else 1.6))),
            )
        if layer != "route" and identity not in labels:
            labels.add(identity)
            px, py = pixels[len(pixels) // 2]
            offset = -17
            if layer == "room":
                px = min(point[0] for point in pixels)
                py = min(point[1] for point in pixels)
                offset = 4
            draw.text((px + 5, py + offset), label, fill=colour)
    draw.text(
        (7, image.height - 17), f"{layout.id} · {layout.revision} · model mm", fill=COLOURS["track"]
    )
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Layout", layout.id)
    metadata.add_text("Revision", layout.revision)
    metadata.add_text("SourceSHA256", layout_hash(layout))
    metadata.add_text("PixelsPerModelMillimetre", f"{factor:.12g}")
    metadata.add_text("ModelViewBox", " ".join(f"{value:.6f}" for value in (x, y, width, height)))
    buffer = BytesIO()
    image.save(buffer, format="PNG", pnginfo=metadata)
    return buffer.getvalue()


def _render(layout: Layout, extension: str, **options) -> bytes:
    if extension == ".svg":
        return svg(layout, **options).encode("utf-8")
    if extension == ".png":
        return png(layout, **options)
    raise ValueError("drawing filename must end in .svg or .png")


def write(layout: Layout, path: Path, **options) -> None:
    write_bytes(path, _render(layout, path.suffix.lower(), **options))


def verify(layout: Layout, path: Path, **options) -> bool:
    """Regenerate the exact drawing to catch stale, clipped or incomplete files."""
    try:
        return path.read_bytes() == _render(layout, path.suffix.lower(), **options)
    except FileNotFoundError:
        return False


def comparison(before: Layout, after: Layout, folder: Path, changed: frozenset[str]) -> None:
    from .viewer import document

    for extent, frame in (
        ("full", frame_for(before, after)),
        ("local", frame_for(before, after, focus=changed)),
    ):
        panels = []
        for label, layout in (("Before", before), ("Candidate", after)):
            for extension in (".svg", ".png"):
                target = folder / f"{extent}-{label.lower()}{extension}"
                write(layout, target, frame=frame, changed=changed)
                if not verify(layout, target, frame=frame, changed=changed):
                    raise ValueError(f"drawing verification failed: {target}")
            panels.append((label, svg(layout, frame=frame, changed=changed)))
        write_bytes(folder / f"{extent}-comparison.html", document(panels).encode("utf-8"))
