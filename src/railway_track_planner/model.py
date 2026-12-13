"""Immutable model-space records. Canonical curves are independent of drawings."""

from __future__ import annotations

from dataclasses import dataclass, fields
from math import isfinite, pi
from typing import Self

from .geometry import Curve, Point, Pose, parse_curve


def number(value: object) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"expected a finite number, got {type(value).__name__}")
    try:
        normalized = float(value)
    except OverflowError:
        raise ValueError("number is outside the supported floating-point range") from None
    if not isfinite(normalized):
        raise ValueError("expected a finite number")
    return normalized or 0.0


def identifier(value: str) -> str:
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError(f"invalid identity {value!r}")
    return value


def keys(data: dict, required: str, optional: str = "") -> None:
    if not isinstance(data, dict):
        raise ValueError("expected an object")
    needed = set(required.split())
    unexpected = data.keys() - needed - set(optional.split())
    if needed - data.keys() or unexpected:
        raise ValueError(
            f"missing fields {sorted(needed - data.keys())}; unknown {sorted(unexpected)}"
        )


def flag(value: object) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"expected a boolean, got {value!r}")
    return value


@dataclass(frozen=True)
class Profile:
    id: str
    scale_ratio: float
    gauge_mm: float

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id scale_ratio gauge_mm")
        profile = cls(identifier(data["id"]), number(data["scale_ratio"]), number(data["gauge_mm"]))
        if profile.scale_ratio <= 0 or profile.gauge_mm <= 0:
            raise ValueError("scale ratio and gauge must be positive")
        return profile

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "scale_ratio": number(self.scale_ratio),
            "gauge_mm": number(self.gauge_mm),
        }


@dataclass(frozen=True)
class Rules:
    endpoint_mm: float
    tangent_rad: float
    curvature_per_mm: float
    min_radius_mm: float
    reverse_min_straight_mm: float
    sample_step_mm: float

    @classmethod
    def parse(cls, data: dict) -> Self:
        names = [field.name for field in fields(cls)]
        keys(data, " ".join(names))
        rules = cls(**{name: number(data[name]) for name in names})
        if (
            min(
                rules.endpoint_mm,
                rules.tangent_rad,
                rules.curvature_per_mm,
                rules.min_radius_mm,
                rules.sample_step_mm,
            )
            <= 0
            or rules.reverse_min_straight_mm < 0
        ):
            raise ValueError("invalid rule limits")
        return rules

    def as_dict(self) -> dict:
        return {field.name: number(getattr(self, field.name)) for field in fields(self)}


@dataclass(frozen=True)
class Port:
    id: str
    pose: Pose

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id x y heading")
        return cls(
            identifier(data["id"]),
            Pose(Point(number(data["x"]), number(data["y"])), number(data["heading"])),
        )

    def as_dict(self) -> dict:
        return {"id": self.id, **self.pose.as_dict()}


@dataclass(frozen=True)
class TrackRoute:
    id: str
    entry: str
    exit: str
    curves: tuple[Curve, ...]
    allow_reverse: bool = True

    @property
    def length(self) -> float:
        return sum(curve.length for curve in self.curves)

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id entry exit curves", "allow_reverse")
        result = cls(
            identifier(data["id"]),
            identifier(data["entry"]),
            identifier(data["exit"]),
            tuple(parse_curve(curve) for curve in data["curves"]),
            flag(data.get("allow_reverse", True)),
        )
        if not result.curves or result.entry == result.exit:
            raise ValueError(f"{result.id}: a track route needs curves and distinct ports")
        return result

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "entry": self.entry,
            "exit": self.exit,
            "curves": [curve.as_dict() for curve in self.curves],
            "allow_reverse": self.allow_reverse,
        }


@dataclass(frozen=True)
class Element:
    id: str
    kind: str
    label: str
    adjustable: bool
    ports: tuple[Port, ...]
    routes: tuple[TrackRoute, ...]
    handedness: str = ""
    toe: str = ""
    crossing_rad: float | None = None

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id kind label adjustable ports routes", "handedness toe crossing_rad")
        item = cls(
            identifier(data["id"]),
            identifier(data["kind"]),
            identifier(data["label"]),
            flag(data["adjustable"]),
            tuple(Port.parse(port) for port in data["ports"]),
            tuple(TrackRoute.parse(route) for route in data["routes"]),
            data.get("handedness", ""),
            data.get("toe", ""),
            None if data.get("crossing_rad") is None else number(data["crossing_rad"]),
        )
        if not item.ports or not item.routes or item.handedness not in ("", "left", "right"):
            raise ValueError(f"{item.id}: invalid track element")
        if item.toe and item.toe not in {port.id for port in item.ports}:
            raise ValueError(f"{item.id}: unknown toe port")
        if item.crossing_rad is not None and not 0 < item.crossing_rad < pi / 2:
            raise ValueError(f"{item.id}: invalid crossing angle")
        return item

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "kind": self.kind,
            "label": self.label,
            "adjustable": self.adjustable,
            "ports": [port.as_dict() for port in sorted(self.ports, key=lambda p: p.id)],
            "routes": [route.as_dict() for route in sorted(self.routes, key=lambda r: r.id)],
            "handedness": self.handedness,
            "toe": self.toe,
            "crossing_rad": (None if self.crossing_rad is None else number(self.crossing_rad)),
        }


@dataclass(frozen=True, order=True)
class Connection:
    a: str
    b: str

    @classmethod
    def parse(cls, data: list) -> Self:
        if not isinstance(data, list) or len(data) != 2 or data[0] == data[1]:
            raise ValueError("a connection needs two different port identities")
        return cls(*sorted(map(identifier, data)))

    def as_dict(self) -> list:
        return [self.a, self.b]


@dataclass(frozen=True)
class Feature:
    """Fixed or adjustable room features, markers and usable track sections."""

    id: str
    kind: str
    label: str
    adjustable: bool
    points: tuple[Point, ...]
    route: str = ""
    usable_mm: tuple[float, float] | tuple[()] = ()

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id kind label adjustable points", "route usable_mm")
        usable = tuple(map(number, data.get("usable_mm", [])))
        route = data.get("route", "")
        if bool(route) != bool(usable) or (usable and (len(usable) != 2 or usable[0] >= usable[1])):
            raise ValueError(f"{data['id']}: usable distance needs a route and ordered limits")
        points = tuple(Point(*map(number, point)) for point in data["points"])
        if not points and not route:
            raise ValueError(f"{data['id']}: feature needs points or a usable track section")
        return cls(
            identifier(data["id"]),
            identifier(data["kind"]),
            identifier(data["label"]),
            flag(data["adjustable"]),
            points,
            route,
            usable,
        )

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "kind": self.kind,
            "label": self.label,
            "adjustable": self.adjustable,
            "points": [[point.x, point.y] for point in self.points],
            "route": self.route,
            "usable_mm": list(map(number, self.usable_mm)),
        }


@dataclass(frozen=True)
class Step:
    route: str
    forward: bool

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "route forward")
        return cls(identifier(data["route"]), flag(data["forward"]))

    def as_dict(self) -> dict:
        return {"route": self.route, "forward": self.forward}


@dataclass(frozen=True)
class Movement:
    id: str
    kind: str
    steps: tuple[Step, ...]
    stop: str
    train_mm: float
    no_reverse: bool

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id kind steps stop train_mm no_reverse")
        result = cls(
            identifier(data["id"]),
            identifier(data["kind"]),
            tuple(Step.parse(step) for step in data["steps"]),
            data["stop"],
            number(data["train_mm"]),
            flag(data["no_reverse"]),
        )
        if not result.steps or result.train_mm < 0:
            raise ValueError(f"{result.id}: movement needs steps and a nonnegative train length")
        return result

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "kind": self.kind,
            "steps": [step.as_dict() for step in self.steps],
            "stop": self.stop,
            "train_mm": number(self.train_mm),
            "no_reverse": self.no_reverse,
        }


@dataclass(frozen=True)
class Spacing:
    id: str
    first: str
    second: str
    minimum_mm: float

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(data, "id first second minimum_mm")
        result = cls(
            identifier(data["id"]),
            identifier(data["first"]),
            identifier(data["second"]),
            number(data["minimum_mm"]),
        )
        if result.minimum_mm <= 0 or result.first == result.second:
            raise ValueError(f"{result.id}: invalid spacing check")
        return result

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "first": self.first,
            "second": self.second,
            "minimum_mm": number(self.minimum_mm),
        }


@dataclass(frozen=True)
class Layout:
    id: str
    revision: str
    intent: str
    profile: Profile
    rules: Rules
    elements: tuple[Element, ...]
    connections: tuple[Connection, ...]
    features: tuple[Feature, ...]
    movements: tuple[Movement, ...]
    spacing: tuple[Spacing, ...]

    @classmethod
    def parse(cls, data: dict) -> Self:
        keys(
            data,
            "schema id revision intent profile rules elements connections features movements spacing",
        )
        if type(data["schema"]) is not int or data["schema"] != 1:
            raise ValueError("unsupported layout schema")
        result = cls(
            identifier(data["id"]),
            identifier(data["revision"]),
            identifier(data["intent"]),
            Profile.parse(data["profile"]),
            Rules.parse(data["rules"]),
            tuple(Element.parse(e) for e in data["elements"]),
            tuple(Connection.parse(c) for c in data["connections"]),
            tuple(Feature.parse(f) for f in data["features"]),
            tuple(Movement.parse(m) for m in data["movements"]),
            tuple(Spacing.parse(s) for s in data["spacing"]),
        )
        identities = [
            item.id
            for item in (*result.elements, *result.features, *result.movements, *result.spacing)
        ]
        identities += [
            item.id for element in result.elements for item in (*element.ports, *element.routes)
        ]
        if len(set(identities)) != len(identities):
            raise ValueError("duplicate record identity")
        if len(set(result.connections)) != len(result.connections):
            raise ValueError("duplicate connection")
        return result

    def as_dict(self) -> dict:
        def records(items: tuple) -> list:
            return [item.as_dict() for item in sorted(items, key=lambda item: item.id)]

        return {
            "schema": 1,
            "id": self.id,
            "revision": self.revision,
            "intent": self.intent,
            "profile": self.profile.as_dict(),
            "rules": self.rules.as_dict(),
            "elements": records(self.elements),
            "features": records(self.features),
            "connections": [connection.as_dict() for connection in sorted(self.connections)],
            "movements": records(self.movements),
            "spacing": records(self.spacing),
        }
