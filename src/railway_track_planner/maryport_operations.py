"""Operational topology and doorway conditions over the accepted Maryport R13 geometry."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field, replace
from functools import cached_property
from itertools import pairwise
from pathlib import Path

from .geometry import Point, Polyline
from .lift_out import FITTED, REMOVED, STATES, LiftOutSpan, door_findings, lift_out_spans
from .maryport import _nearest_chainage
from .maryport_xo3 import ARCHIVE_NAME, read_release
from .model import Connection, Layout, TrackRoute, identifier, keys, number
from .operations import RoutePath, Traversal, find_traversal_path
from .storage import layout_hash, read_json, recover
from .validation import Finding, JunctionContact, blocking, validate


@dataclass(frozen=True)
class Turnout:
    """A toe on a host route with an explicit common side and branch mate."""

    id: str
    host: str
    station_mm: float
    common_side: str
    branch_port: str
    contact: JunctionContact

    @property
    def common_port(self) -> str:
        return f"{self.id}.common"

    @property
    def normal_port(self) -> str:
        return f"{self.id}.normal"

    @property
    def connections(self) -> tuple[Connection, Connection]:
        return (
            Connection(self.common_port, self.normal_port),
            Connection(self.common_port, self.branch_port),
        )

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "host": self.host,
            "host_chainage_mm": self.station_mm,
            "toe_mm": self.contact.point.as_dict(),
            "common_side": self.common_side,
            "common_port": self.common_port,
            "normal_port": self.normal_port,
            "branch_port": self.branch_port,
            "permitted_connections": [connection.as_dict() for connection in self.connections],
        }


@dataclass(frozen=True)
class Section:
    """A chainage interval on an unchanged accepted route."""

    id: str
    route: str
    entry: str
    exit: str
    start_mm: float
    end_mm: float
    removable: bool = False

    def traversal(self) -> Traversal:
        return Traversal(self.id, self.entry, self.exit, self.end_mm - self.start_mm)


@dataclass(frozen=True)
class _Cut:
    chainage: float
    before: str
    after: str


def _centreline(route: TrackRoute) -> Polyline:
    if len(route.curves) != 1 or not isinstance(route.curves[0], Polyline):
        raise ValueError(f"{route.id}: expected one accepted centreline")
    return route.curves[0]


def _turnout(
    row: dict,
    routes: dict[str, TrackRoute],
    by_port: dict[str, TrackRoute],
    datums: dict,
    tolerance: float,
) -> Turnout:
    keys(row, "id host datum common_side branch_port contact_radius_mm")
    identity, host_id, datum, side, branch_port = (
        identifier(row[name]) for name in ("id", "host", "datum", "common_side", "branch_port")
    )
    host = routes[host_id]
    branch = by_port[branch_port]
    radius = number(row["contact_radius_mm"])
    if radius <= 0 or side not in ("before", "after") or host is branch:
        raise ValueError(f"{identity}: invalid turnout declaration")
    toe = Point(*datums[datum])
    host_line, branch_line = _centreline(host), _centreline(branch)
    branch_start = branch_port == branch.entry
    mate = branch_line.start.point if branch_start else branch_line.end.point
    if mate.distance_to(toe) > tolerance:
        raise ValueError(f"{identity}: branch endpoint differs from the source toe")
    station = _nearest_chainage(toe, host_line.points)
    if not 0 < station < host_line.length:
        raise ValueError(f"{identity}: host toe is not interior to the accepted route")

    # The station branch has a short sampled toe kink. Compare chords several
    # millimetres from the toe to verify facing without changing any samples.
    common_station = (
        max(0.0, station - 8) if side == "before" else min(host_line.length, station + 8)
    )
    branch_probe = min(branch_line.length, 8)
    branch_station = branch_probe if branch_start else branch_line.length - branch_probe
    h = host_line.pose_at(common_station).point
    origin = host_line.pose_at(station).point
    b = branch_line.pose_at(branch_station).point
    if (h.x - origin.x) * (b.x - mate.x) + (h.y - origin.y) * (b.y - mate.y) >= 0:
        raise ValueError(f"{identity}: common side disagrees with the accepted branch direction")
    contact = JunctionContact(host_id, branch.id, toe, radius)
    return Turnout(identity, host_id, station, side, branch_port, contact)


def _network(
    layout: Layout,
    routes: dict[str, TrackRoute],
    turnouts: tuple[Turnout, ...],
    spans: tuple[LiftOutSpan, ...],
) -> tuple[tuple[Section, ...], tuple[Connection, ...]]:
    cuts = defaultdict(list)
    connections = list(layout.connections)
    removable = {}
    for turnout in turnouts:
        common, normal = turnout.common_port, turnout.normal_port
        before, after = (common, normal) if turnout.common_side == "before" else (normal, common)
        cuts[turnout.host].append(_Cut(turnout.station_mm, before, after))
        connections.extend(turnout.connections)

    for span in spans:
        name = f"NE-{span.route.removesuffix('.route')}"
        west_deck, east_deck = f"{name}.west.deck", f"{name}.east.deck"
        west_fixed, east_fixed = f"{name}.west.fixed", f"{name}.east.fixed"
        cuts[span.route].extend(
            (_Cut(span.start_mm, west_fixed, west_deck), _Cut(span.end_mm, east_deck, east_fixed))
        )
        connections.extend((Connection(west_fixed, west_deck), Connection(east_deck, east_fixed)))
        removable[west_deck, east_deck] = f"{name}.insert"

    sections = []
    for route in routes.values():
        separators = (
            _Cut(0.0, route.entry, route.entry),
            *sorted(cuts[route.id], key=lambda cut: cut.chainage),
            _Cut(route.length, route.exit, route.exit),
        )
        for index, (start, end) in enumerate(pairwise(separators), 1):
            if start.chainage >= end.chainage:
                raise ValueError(f"{route.id}: operational cuts coincide or lie beyond the route")
            insert = removable.get((start.after, end.before))
            identity = insert or (route.id if len(separators) == 2 else f"{route.id}.{index}")
            sections.append(
                Section(
                    identity,
                    route.id,
                    start.after,
                    end.before,
                    start.chainage,
                    end.chainage,
                    insert is not None,
                )
            )
    if sum(section.removable for section in sections) != len(spans):
        raise ValueError("a turnout cuts through a removable insert span")
    return tuple(sections), tuple(connections)


@dataclass(frozen=True)
class MaryportOperations:
    """Planning state derived from a fingerprinted, read-only R13 layout."""

    layout: Layout
    source_sha256: str
    turnouts: tuple[Turnout, ...]
    lift_out_spans: tuple[LiftOutSpan, ...]
    sections: tuple[Section, ...]
    connections: tuple[Connection, ...]
    _source: dict = field(repr=False)

    @cached_property
    def _static_findings(self) -> tuple[Finding, ...]:
        # Only the door sweep changes with the operating condition. Validate the
        # fixed source against all other rules and the bounded toe contacts.
        fixed_obstacles = tuple(
            feature for feature in self.layout.features if feature.id != "NE-DOOR-SWING"
        )
        return validate(
            replace(self.layout, features=fixed_obstacles),
            junction_contacts=tuple(turnout.contact for turnout in self.turnouts),
        )

    def findings(self, lift_out: str, *, door_open: bool) -> tuple[Finding, ...]:
        door = door_findings(self.layout, self._source, lift_out, door_open=door_open)
        return tuple(
            sorted(
                (*self._static_findings, *door),
                key=lambda item: (item.rule, item.subject, item.detail),
            )
        )

    def find_path(self, lift_out: str, from_port: str, to_port: str) -> RoutePath | None:
        """Find a continuous movement in the selected track state, without reversals."""
        if lift_out not in STATES:
            raise ValueError(f"unknown lift-out state {lift_out!r}")
        ports = {port for item in self.sections for port in (item.entry, item.exit)}
        if unknown := {from_port, to_port} - ports:
            raise ValueError(f"unknown port: {', '.join(sorted(unknown))}")
        active = tuple(item for item in self.sections if lift_out == FITTED or not item.removable)
        available_ports = {port for item in active for port in (item.entry, item.exit)}
        if {from_port, to_port} - available_ports:
            return None
        return find_traversal_path(
            (item.traversal() for item in active),
            self.connections,
            available_ports,
            from_port,
            to_port,
        )


def load_operations(state_path: Path) -> MaryportOperations:
    """Load the accepted R13 state and its separate, hash-pinned turnout record."""
    layout = recover(state_path)
    source_hash = layout_hash(layout)
    directory = state_path.resolve().parent
    record = read_json(directory / "operations-r13.json")
    keys(record, "schema layout_sha256 turnouts")
    if (layout.id, layout.revision) != ("maryport", "R13"):
        raise ValueError("Maryport operations require the accepted R13 layout")
    if (
        type(record["schema"]) is not int
        or record["schema"] != 1
        or record["layout_sha256"] != source_hash
    ):
        raise ValueError("turnout record does not match the accepted R13 geometry hash")
    source = read_release(directory / "historical-xo3" / ARCHIVE_NAME).closer
    datums = {f"keypoints.{name}": point for name, point in source["keypoints"].items()}
    datums.update({name: source[name] for name in ("main_toe", "yard_toe")})
    routes = {route.id: route for element in layout.elements for route in element.routes}
    by_port = {port: route for route in routes.values() for port in (route.entry, route.exit)}
    turnouts = tuple(
        _turnout(row, routes, by_port, datums, layout.rules.endpoint_mm)
        for row in record["turnouts"]
    )
    if len({item.id for item in turnouts}) != len(turnouts) or len(
        {item.branch_port for item in turnouts}
    ) != len(turnouts):
        raise ValueError("turnout IDs and branch mates must be unique")
    spans = lift_out_spans(layout, source)
    sections, connections = _network(layout, routes, turnouts, spans)
    return MaryportOperations(layout, source_hash, turnouts, spans, sections, connections, source)


def state_report(model: MaryportOperations, lift_out: str, *, door_open: bool) -> dict:
    """Report whether the door can open and which spans are available."""
    findings = model.findings(lift_out, door_open=door_open)
    operable = not blocking(findings)
    return {
        "layout": model.layout.id,
        "revision": model.layout.revision,
        "source_sha256": model.source_sha256,
        "lift_out": lift_out,
        "door": "open" if door_open else "closed",
        "operable": operable,
        "turnouts": [turnout.as_dict() for turnout in model.turnouts],
        "lift_out_sections": [
            {
                "id": section.id,
                "route": section.route,
                "start_mm": section.start_mm,
                "end_mm": section.end_mm,
                "entry": section.entry,
                "exit": section.exit,
                "present": lift_out != REMOVED,
                "available": lift_out != REMOVED and operable,
            }
            for section in model.sections
            if section.removable
        ],
        "findings": [finding.as_dict() for finding in findings],
    }
