"""Portal from a constrained design instruction to a reproducible candidate."""

from dataclasses import asdict

import pytest

from railway_track_planner.demo import layout, request
from railway_track_planner.instructions import translate
from railway_track_planner.storage import canonical


def test_translate_move() -> None:
    baseline = layout()
    result = translate(
        baseline,
        "Move XO3 closer to XO1 without introducing reverse curvature.",
        "R01-XO3-01",
        420,
        660,
        10,
    )
    assert canonical(asdict(result)) == canonical(asdict(request(baseline)))


def test_translate_rejects_implicit_scope_change() -> None:
    with pytest.raises(ValueError, match="expected"):
        translate(
            layout(), "Move XO3 closer and reposition the baseboard seam", "NEW", 420, 660, 10
        )


def test_translate_rejects_fixed_geometry() -> None:
    with pytest.raises(ValueError, match="adjustable target"):
        translate(
            layout(), "Move MAIN closer to XO1 without reverse curvature", "NEW", 420, 660, 10
        )
