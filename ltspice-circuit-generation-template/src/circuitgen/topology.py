from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping


CORE_KINDS = frozenset({"R", "C", "L", "V", "I", "D", "Q", "M", "X"})
ORDERED_PINS = {
    "V": ("P", "N"),
    "I": ("P", "N"),
    "D": ("A", "K"),
    "Q": ("C", "B", "E", "S"),
    "M": ("D", "G", "S", "B"),
}
UNORDERED_KINDS = frozenset({"R", "C", "L"})


def normalize_net(net: str) -> str:
    value = str(net).strip().casefold()
    if not value:
        raise ValueError("net name must not be empty")
    if any(char.isspace() for char in value):
        raise ValueError(f"net name contains whitespace: {net!r}")
    return "0" if value == "gnd" else value


def _normalize_pins(kind: str, pins: Mapping[str, str]) -> dict[str, str]:
    if not pins:
        raise ValueError(f"{kind} component has no pins")
    normalized: dict[str, str] = {}
    for raw_pin, raw_net in pins.items():
        pin = str(raw_pin).strip().upper()
        if kind in {"V", "I"}:
            pin = {"+": "P", "-": "N"}.get(pin, pin)
        elif kind == "D":
            pin = {"+": "A", "-": "K"}.get(pin, pin)
        normalized[pin] = normalize_net(raw_net)
    return normalized


@dataclass(frozen=True)
class AnalysisSpec:
    type: str
    command: str

    @classmethod
    def from_value(cls, value: Any) -> "AnalysisSpec":
        if isinstance(value, str):
            command = value.strip()
            match = command.split(maxsplit=1)
            analysis_type = match[0].lstrip(".").lower() if match else ""
        elif isinstance(value, Mapping):
            analysis_type = str(value.get("type", "")).strip().lower()
            command = str(value.get("command", "")).strip()
        else:
            raise ValueError(f"unsupported analysis entry: {value!r}")
        if not analysis_type or not command.startswith("."):
            raise ValueError(f"invalid analysis entry: {value!r}")
        return cls(type=analysis_type, command=command)


@dataclass(frozen=True)
class ComponentContract:
    ref: str
    kind: str
    pins: dict[str, str]
    value: str | None = None
    model: str | None = None
    params: dict[str, Any] = field(default_factory=dict)
    allowed_open_pins: tuple[str, ...] = ()
    template_symbol_id: str | None = None

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ComponentContract":
        ref = str(data.get("ref", "")).strip()
        kind = str(data.get("kind", "")).strip().upper()
        if not ref:
            raise ValueError("component reference is required")
        if kind not in CORE_KINDS:
            raise ValueError(
                f"{ref}: unsupported primitive {kind!r}; "
                f"supported primitives are {sorted(CORE_KINDS)}"
            )
        pins = _normalize_pins(kind, data.get("pins", {}))
        if kind in UNORDERED_KINDS and len(pins) != 2:
            raise ValueError(f"{ref}: {kind} requires exactly two pins")
        if kind in {"V", "I", "D"} and len(pins) != 2:
            raise ValueError(f"{ref}: {kind} requires exactly two pins")
        open_pins = tuple(str(pin).upper() for pin in data.get("allowed_open_pins", []))
        unknown_open = set(open_pins) - set(pins)
        if unknown_open:
            raise ValueError(f"{ref}: unknown open pins {sorted(unknown_open)}")
        return cls(
            ref=ref,
            kind=kind,
            pins=pins,
            value=None if data.get("value") is None else str(data["value"]),
            model=None if data.get("model") is None else str(data["model"]),
            params=dict(data.get("params", {})),
            allowed_open_pins=open_pins,
            template_symbol_id=(
                None
                if data.get("template_symbol_id") is None
                else str(data["template_symbol_id"])
            ),
        )

    def ordered_pins(self) -> tuple[tuple[str, str], ...]:
        if self.kind in UNORDERED_KINDS:
            return tuple(sorted(self.pins.items()))
        if self.kind in ORDERED_PINS:
            return tuple(
                (pin, self.pins[pin])
                for pin in ORDERED_PINS[self.kind]
                if pin in self.pins
            )
        return tuple(self.pins.items())

    def ordered_nets(self) -> tuple[str, ...]:
        return tuple(net for _, net in self.ordered_pins())

    def canonical(self) -> dict[str, Any]:
        return {
            "ref": self.ref.casefold(),
            "kind": self.kind,
            "pins": sorted(self.pins.items()),
            "value": self.value,
            "model": None if self.model is None else self.model.casefold(),
            "params": self.params,
            "allowed_open_pins": sorted(self.allowed_open_pins),
        }


@dataclass(frozen=True)
class TopologyContract:
    schema_version: int
    revision: str
    feature_id: str
    ports: dict[str, str]
    components: dict[str, ComponentContract]
    analyses: tuple[AnalysisSpec, ...]
    probes: tuple[str, ...]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "TopologyContract":
        schema_version = int(data.get("schema_version", 1))
        if schema_version != 1:
            raise ValueError(f"unsupported topology schema version: {schema_version}")
        revision = str(data.get("revision", "r001")).strip()
        feature_id = str(data.get("feature_id", "F001")).strip()
        ports = {
            str(name): normalize_net(net)
            for name, net in dict(data.get("ports", {})).items()
        }
        component_items = list(data.get("components", []))
        if not component_items:
            raise ValueError("topology has no components")
        components: dict[str, ComponentContract] = {}
        seen: set[str] = set()
        for item in component_items:
            component = ComponentContract.from_dict(item)
            key = component.ref.casefold()
            if key in seen:
                raise ValueError(f"duplicate component reference: {component.ref}")
            seen.add(key)
            components[component.ref] = component
        analyses = tuple(
            AnalysisSpec.from_value(item) for item in data.get("analyses", [])
        )
        probes = tuple(str(probe) for probe in data.get("probes", []))
        return cls(
            schema_version=schema_version,
            revision=revision,
            feature_id=feature_id,
            ports=ports,
            components=components,
            analyses=analyses,
            probes=probes,
        )

    @classmethod
    def load(cls, path: str | Path) -> "TopologyContract":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(data)

    @property
    def topology_hash(self) -> str:
        canonical = {
            "schema_version": self.schema_version,
            "feature_id": self.feature_id.casefold(),
            "ports": sorted(self.ports.items()),
            "components": [
                self.components[ref].canonical()
                for ref in sorted(self.components, key=str.casefold)
            ],
        }
        blob = json.dumps(
            canonical,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
        return "sha256:" + hashlib.sha256(blob).hexdigest()

