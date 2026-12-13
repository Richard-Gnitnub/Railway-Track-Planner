import json
from pathlib import Path

import pytest

from railway_track_planner.barrow import ARCHIVE_NAME, audit_r17, import_r17
from railway_track_planner.maryport import audit_r12
from railway_track_planner.model import Layout
from railway_track_planner.storage import layout_hash

LAYOUTS = Path(__file__).resolve().parents[1] / "layouts"
BARROW = LAYOUTS / "barrow" / "source" / ARCHIVE_NAME
MARYPORT = LAYOUTS / "maryport" / "source"


def test_barrow_r17_constraints_are_isolated_from_maryport():
    barrow = audit_r17(BARROW)
    assert barrow["revision"] == "Barrow R17"
    assert barrow["centres_mm"] == {"P1-D1 at TO3": 60.0, "D1-D2 nominal parallel": 55.0}
    assert barrow["properties"]["to3_ratio"] == 7.1
    maryport = audit_r12(MARYPORT)
    assert maryport["source_checks"]["straight_main_centres_south_52_5_mm"]
    assert 52.5 not in barrow["centres_mm"].values()


def test_barrow_r17_rejects_maryport_source_substitution():
    with pytest.raises(ValueError, match="Barrow R17 source archive fingerprint changed"):
        audit_r17(MARYPORT / "Maryport_R12_Geometry.json")


def test_barrow_r17_projection_preserves_native_vertices(tmp_path):
    layout = import_r17(BARROW.parent)
    expected = json.loads((BARROW.parent / "r17-wires.json").read_bytes())
    assert (layout.id, layout.revision) == ("barrow", "R17")
    assert not any(item.adjustable for item in (*layout.elements, *layout.features))
    for track in layout.elements:
        curve = track.routes[0].curves[0]
        assert [[point.x, point.y] for point in curve.points] == expected[track.id.lower()]
    assert layout_hash(Layout.parse(layout.as_dict())) == layout_hash(layout)
    (tmp_path / ARCHIVE_NAME).symlink_to(BARROW)
    (tmp_path / "r17-wires.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="Barrow R17 ordered native wire fingerprint changed"):
        import_r17(tmp_path)
