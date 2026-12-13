"""Protect aligned viewer output and the export identity contract."""

import pytest

from railway_track_planner.viewer import document


def drawing(frame: str = "0 0 1000 500") -> str:
    return (
        '<?xml version="1.0"?>'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{frame}">'
        '<g data-layer="track">'
        '<path data-id="XO3" data-status="Adjustable" d="M 0 0 L 100 50"/>'
        "</g></svg>"
    )


def test_viewer_retains_stable_ids_layers_and_escaped_labels() -> None:
    result = document([("Before & locked", drawing()), ("After", drawing())])

    assert result.count('<svg xmlns="http://www.w3.org/2000/svg"') == 2
    assert result.count('data-id="XO3"') == 2
    assert result.count('<g data-layer="track">') == 2
    assert "Before &amp; locked" in result
    assert "<?xml" not in result


@pytest.mark.parametrize("frame", ["0 0 nan 500", "0 0 0 500", "0 a 10 500", "0 0 100"])
def test_viewer_rejects_unusable_frames(frame: str) -> None:
    with pytest.raises(ValueError, match="viewBox"):
        document([("Drawing", drawing(frame))])


def test_viewer_rejects_misaligned_comparison() -> None:
    with pytest.raises(ValueError, match="same drawing frame"):
        document([("Before", drawing()), ("After", drawing("10 10 1000 500"))])
