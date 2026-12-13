from pathlib import Path

import pytest

from railway_track_planner.maryport import import_r12, import_r13
from railway_track_planner.maryport_xo3 import read_release
from railway_track_planner.storage import layout_hash, read_json, recover, write_json

MARYPORT = Path(__file__).resolve().parents[1] / "layouts" / "maryport"
ARCHIVE = MARYPORT / "historical-xo3" / "Maryport_R12_XO3_Site_Update.zip"


def test_maryport_r13_recovers_owner_selected_projection():
    state = read_json(MARYPORT / "state.json")
    decision = read_json(MARYPORT / state["acceptance"])
    layout = recover(MARYPORT / "state.json")
    release = read_release(ARCHIVE)
    assert (layout.id, layout.revision) == ("maryport", "R13")
    assert release.closer["revision"] == "R12-XO3-CLOSER-ALIGNMENT"
    assert release.closer_sha256 in decision["evidence"]
    assert release.archive_sha256 in decision["evidence"]
    assert layout_hash(layout) == layout_hash(import_r13(ARCHIVE))


def test_maryport_r13_preserves_nominal_source_and_locked_tracks():
    release = read_release(ARCHIVE)
    historical = import_r12(MARYPORT / "source")
    layout = import_r13(ARCHIVE)
    historical_tracks = {element.id: element for element in historical.elements}
    for element in layout.elements:
        assert not element.adjustable
        if element.id != "XO3":
            assert element == historical_tracks[element.id]
        else:
            curve = element.routes[0].curves[0]
            assert [[point.x, point.y] for point in curve.points] == release.closer["xo3"]
            assert not curve.has_analytic_curvature
    previous_features = {feature.id: feature for feature in historical.features}
    for feature in layout.features:
        if feature.id == "HEADSHUNT-ROUTE-SURVEY":
            assert [[point.x, point.y] for point in feature.points] == release.closer["headshunt"]
        else:
            assert feature == previous_features[feature.id]
    assert layout.connections == historical.connections
    assert not layout.movements


def test_maryport_r13_rejects_historical_projection_as_accepted(tmp_path):
    state = read_json(MARYPORT / "state.json")
    write_json(tmp_path / "state.json", state)
    write_json(tmp_path / state["acceptance"], read_json(MARYPORT / state["acceptance"]))
    write_json(tmp_path / state["accepted"], import_r12(MARYPORT / "source").as_dict())
    with pytest.raises(ValueError, match="accepted data and recorded acceptance disagree"):
        recover(tmp_path / "state.json")
