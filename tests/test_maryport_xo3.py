"""Historical XO3 evidence and negative scope checks."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

from railway_track_planner.maryport_xo3 import ARCHIVE_NAME, audit_release, read_release
from railway_track_planner.storage import digest

MARYPORT = Path(__file__).resolve().parents[1] / "layouts" / "maryport"
ARCHIVE = MARYPORT / "historical-xo3" / ARCHIVE_NAME


def test_historical_replay_matches_independently_verified_geometry() -> None:
    release = read_release(ARCHIVE)
    evidence = audit_release(release)

    assert (
        digest((MARYPORT / "source/Maryport_R12_Geometry.json").read_bytes())
        == (release.reference_report["input_sha256"]["R12"])
    )
    assert evidence["declared_fixed_records"] == 17
    assert evidence["analytic_checks"] == {
        "intervals_checked": 160,
        "vertices_checked": 2162,
        "no_reverse_curvature": True,
        "sampled_minimum_radius_mm": pytest.approx(652.239410),
        "continuous_radius_lower_bound_mm": pytest.approx(605.006725),
    }
    assert evidence["measurements"]["nominal_longitudinal_gap_XO1_rail_end_to_XO3_heel_mm"] == (
        pytest.approx(31.6323185)
    )


def test_historical_replay_rejects_unrelated_source_drift() -> None:
    release = read_release(ARCHIVE)
    damaged = deepcopy(release.closer)
    damaged["seams"][0][0][0] += 0.5

    with pytest.raises(ValueError, match="outside the XO3 scope changed: seams"):
        audit_release(replace(release, closer=damaged))


def test_historical_replay_rejects_substituted_archive(tmp_path: Path) -> None:
    candidate = tmp_path / ARCHIVE_NAME
    candidate.write_bytes(ARCHIVE.read_bytes() + b"changed archive")

    with pytest.raises(ValueError, match="outer archive hash"):
        read_release(candidate)
