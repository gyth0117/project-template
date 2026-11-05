from __future__ import annotations

from dataclasses import dataclass

from .topology import ComponentContract, TopologyContract, UNORDERED_KINDS


@dataclass(frozen=True)
class ParsedElement:
    ref: str
    kind: str
    nets: tuple[str, ...]
    value: str | None
    model: str | None


@dataclass(frozen=True)
class NetlistDiff:
    ok: bool
    issues: tuple[str, ...]


def _clean_net(net: str) -> str:
    value = net.strip().casefold()
    return "0" if value == "gnd" else value


def _value(tokens: list[str], start: int) -> str | None:
    value = " ".join(token for token in tokens[start:] if token).strip()
    return value or None


def parse_spice_netlist(text: str) -> dict[str, ParsedElement]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return {}
    body = lines[1:]
    parsed: dict[str, ParsedElement] = {}
    for line in body:
        if line.startswith(("*", ".")) or line.startswith("+"):
            continue
        tokens = line.split()
        if len(tokens) < 2:
            continue
        ref = tokens[0]
        prefix = ref[0].upper()
        if prefix in {"R", "C", "L"}:
            if len(tokens) < 4:
                raise ValueError(f"{ref}: malformed {prefix} element")
            element = ParsedElement(
                ref=ref,
                kind=prefix,
                nets=(_clean_net(tokens[1]), _clean_net(tokens[2])),
                value=_value(tokens, 3),
                model=None,
            )
        elif prefix in {"V", "I"}:
            if len(tokens) < 4:
                raise ValueError(f"{ref}: malformed {prefix} element")
            element = ParsedElement(
                ref=ref,
                kind=prefix,
                nets=(_clean_net(tokens[1]), _clean_net(tokens[2])),
                value=_value(tokens, 3),
                model=None,
            )
        elif prefix == "D":
            if len(tokens) < 4:
                raise ValueError(f"{ref}: malformed diode element")
            element = ParsedElement(
                ref=ref,
                kind="D",
                nets=(_clean_net(tokens[1]), _clean_net(tokens[2])),
                value=None,
                model=tokens[3],
            )
        elif prefix in {"Q", "M", "X"}:
            if len(tokens) < 4:
                raise ValueError(f"{ref}: malformed {prefix} element")
            element = ParsedElement(
                ref=ref,
                kind=prefix,
                nets=tuple(_clean_net(token) for token in tokens[1:-1]),
                value=None,
                model=tokens[-1],
            )
        else:
            raise ValueError(f"unsupported netlist element: {line}")
        key = ref.casefold()
        if key in {existing.casefold() for existing in parsed}:
            raise ValueError(f"duplicate netlist reference: {ref}")
        parsed[ref] = element
    return parsed


def _normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    return " ".join(value.strip().casefold().split())


def _compare_component(
    expected: ComponentContract,
    actual: ParsedElement,
) -> list[str]:
    issues: list[str] = []
    if expected.kind != actual.kind:
        issues.append(
            f"{expected.ref}: kind differs "
            f"(expected {expected.kind}, actual {actual.kind})"
        )
        return issues
    expected_nets = expected.ordered_nets()
    if expected.kind in UNORDERED_KINDS:
        if set(expected_nets) != set(actual.nets):
            issues.append(
                f"{expected.ref}: pins differ "
                f"(expected {expected_nets}, actual {actual.nets})"
            )
    elif tuple(expected_nets) != actual.nets:
        issues.append(
            f"{expected.ref}: pins differ "
            f"(expected {expected_nets}, actual {actual.nets})"
        )
    if expected.value is not None:
        if _normalize_text(expected.value) != _normalize_text(actual.value):
            issues.append(
                f"{expected.ref}: value differs "
                f"(expected {expected.value!r}, actual {actual.value!r})"
            )
    if expected.model is not None:
        if _normalize_text(expected.model) != _normalize_text(actual.model):
            issues.append(
                f"{expected.ref}: model differs "
                f"(expected {expected.model!r}, actual {actual.model!r})"
            )
    return issues


def compare_netlist(
    topology: TopologyContract,
    netlist_text: str,
) -> NetlistDiff:
    actual = parse_spice_netlist(netlist_text)
    expected_by_key = {ref.casefold(): comp for ref, comp in topology.components.items()}
    actual_by_key = {ref.casefold(): element for ref, element in actual.items()}
    issues: list[str] = []
    for key, comp in expected_by_key.items():
        if key not in actual_by_key:
            issues.append(f"{comp.ref}: missing component")
            continue
        issues.extend(_compare_component(comp, actual_by_key[key]))
    for key, element in actual_by_key.items():
        if key not in expected_by_key:
            issues.append(f"{element.ref}: unexpected component")
    return NetlistDiff(ok=not issues, issues=tuple(issues))

