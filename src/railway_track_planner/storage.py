"""Canonical JSON and revision recovery. Generated files never update the accepted pointer."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path

from .model import Layout, keys


def canonical(data: object) -> bytes:
    return (
        json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    ).encode("utf-8")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _unique(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def read_json(path: Path) -> dict:
    return json.loads(path.read_bytes(), object_pairs_hook=_unique)


def read_layout(path: Path) -> Layout:
    return Layout.parse(read_json(path))


def write_bytes(path: Path, data: bytes) -> None:
    """Use atomic replacement so readers never see half of a written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        file.write(data)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_json(path: Path, data: object) -> None:
    write_bytes(path, canonical(data))


def layout_hash(layout: Layout) -> str:
    return digest(canonical(layout.as_dict()))


def recover(state_path: Path) -> Layout:
    """Check the accepted pointer against its separate recorded acceptance."""
    state = read_json(state_path)
    keys(state, "schema layout_id accepted acceptance")
    if state["schema"] != 1:
        raise ValueError("unsupported project state schema")
    root = state_path.resolve().parent
    accepted_path = (root / state["accepted"]).resolve()
    decision_path = (root / state["acceptance"]).resolve()
    if accepted_path.parent != root / "revisions" or decision_path.parent != root / "decisions":
        raise ValueError("accepted revision and acceptance must come from the project records")
    decision = read_json(decision_path)
    keys(decision, "layout_id revision sha256 decision authority evidence")
    layout = read_layout(accepted_path)
    if (
        state["layout_id"] != layout.id
        or decision["layout_id"] != layout.id
        or decision["revision"] != layout.revision
        or decision["sha256"] != layout_hash(layout)
        or decision["decision"] != "accept"
        or not decision["authority"]
        or not decision["evidence"]
    ):
        raise ValueError("accepted data and recorded acceptance disagree")
    return layout
