"""Check that missing and skipped regressions cannot pass the release gate."""

import subprocess
import sys
from pathlib import Path
from shutil import copyfile

import pytest

GATE = Path(__file__).resolve().parents[1] / "scripts" / "check_test_evidence.py"
MANIFEST = "tests/test_layout.py::test_geometry\ntests/test_layout.py::test_locked\n"
GEOMETRY = '<testcase classname="tests.test_layout" name="test_geometry"/>'
LOCKED = '<testcase classname="tests.test_layout" name="test_locked"/>'


def _run_gate(tmp_path: Path, test_cases: str, manifest: str = MANIFEST):
    script = tmp_path / GATE.name
    copyfile(GATE, script)
    (tmp_path / "required_regressions.txt").write_text(manifest, encoding="utf-8")
    report = tmp_path / "report.xml"
    report.write_text(f"<testsuite>{test_cases}</testsuite>", encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(script), str(report)], capture_output=True, text=True, check=False
    )


def test_evidence_gate_accepts_all_required_passes(tmp_path):
    result = _run_gate(tmp_path, GEOMETRY + LOCKED)

    assert result.returncode == 0
    assert "Regression evidence complete. 2 cases." in result.stdout


def test_evidence_gate_rejects_missing_and_duplicate_regressions(tmp_path):
    result = _run_gate(tmp_path, GEOMETRY * 2)

    assert result.returncode == 1
    assert "Missing test: tests/test_layout.py::test_locked" in result.stdout
    assert "Duplicate test result: tests/test_layout.py::test_geometry" in result.stdout


@pytest.mark.parametrize(
    ("result", "outcome"),
    [
        ('<skipped type="pytest.xfail"/>', "skipped"),
        ("<failure/>", "failure"),
        ("<error/>", "error"),
    ],
)
def test_evidence_gate_rejects_skip_failure_and_error(tmp_path, result, outcome):
    unavailable = f'<testcase classname="tests.test_layout" name="test_locked">{result}</testcase>'
    failed = _run_gate(tmp_path, GEOMETRY + unavailable)

    assert failed.returncode == 1
    assert f"Test reported {outcome}: tests/test_layout.py::test_locked" in failed.stdout


@pytest.mark.parametrize("manifest", ["# no required tests", "test.py::test_a\ntest.py::test_a"])
def test_evidence_gate_rejects_empty_or_duplicate_manifest(tmp_path, manifest):
    result = _run_gate(tmp_path, GEOMETRY + LOCKED, manifest)

    assert result.returncode == 1
    assert "manifest is empty or has duplicate" in result.stdout
