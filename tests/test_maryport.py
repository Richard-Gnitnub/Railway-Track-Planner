import json
from math import pi
from pathlib import Path

import pytest

from railway_track_planner.geometry import Polyline, angle_delta
from railway_track_planner.maryport import (
    GEOMETRY_FILE,
    VERIFICATION_FILE,
    SourceError,
    audit_r12,
    import_r12,
)
from railway_track_planner.model import Layout
from railway_track_planner.storage import layout_hash

SOURCE = Path(__file__).resolve().parents[1] / "layouts" / "maryport" / "source"


def test_r12_preserves_original_vertices_and_fixed_features():
    raw = json.loads((SOURCE / GEOMETRY_FILE).read_bytes())
    layout = import_r12(SOURCE)
    elements = {element.id: element for element in layout.elements}
    features = {feature.id: feature for feature in layout.features}
    assert (layout.id, layout.revision) == ("maryport", "R12")
    assert not any(item.adjustable for item in (*layout.elements, *layout.features))
    for identity, source_field in (("UP", "inner"), ("XO3", "xo3"), ("HEADSHUNT", "headshunt")):
        curve = elements[identity].routes[0].curves[0]
        assert isinstance(curve, Polyline)
        assert [[point.x, point.y] for point in curve.points] == raw[source_field]
        assert not curve.has_analytic_curvature
    for index, seam in enumerate(raw["seams"], 1):
        assert [[p.x, p.y] for p in features[f"SEAM-{index:02}"].points] == seam
    assert features["ROOM"].points[2].as_dict() == {"x": 2750.0, "y": 3340.0}
    for name, expected in (("PLATFORM-BERTH", 1250.0), ("HEADSHUNT-BERTH", 280.0)):
        start, end = features[name].usable_mm
        assert end - start == pytest.approx(expected, abs=0.001)
    assert layout_hash(Layout.parse(layout.as_dict())) == layout_hash(layout)


def test_r12_direct_connections_have_matching_positions_and_outward_tangents():
    layout = import_r12(SOURCE)
    ports = {port.id: port.pose for element in layout.elements for port in element.ports}
    for link in layout.connections:
        a, b = ports[link.a], ports[link.b]
        assert a.point.distance_to(b.point) <= layout.rules.endpoint_mm
        assert abs(angle_delta(a.heading, b.heading + pi)) <= layout.rules.tangent_rad


def test_r12_original_xo3_is_detected_as_reverse_curvature():
    report = audit_r12(SOURCE)
    assert all(report["source_checks"].values())
    baseline = report["baseline_measurements"]
    low, high = baseline["xo3_sampled_signed_curvature_per_mm"]
    assert low < -0.0007 and high > 0.0007
    assert baseline["source_reference_train_mm"] == pytest.approx(1173.644)
    assert baseline["up_insert_sampled_mm"] == pytest.approx(833.09, abs=0.001)
    assert baseline["down_insert_sampled_mm"] == pytest.approx(881.832, abs=0.001)


@pytest.mark.parametrize("changed_name", (GEOMETRY_FILE, VERIFICATION_FILE))
def test_r12_rejects_resealed_or_substituted_source(tmp_path, changed_name):
    for name in (GEOMETRY_FILE, VERIFICATION_FILE):
        content = (SOURCE / name).read_bytes()
        (tmp_path / name).write_bytes(content + (b"\n" if name == changed_name else b""))
    with pytest.raises(SourceError, match=changed_name):
        import_r12(tmp_path)
