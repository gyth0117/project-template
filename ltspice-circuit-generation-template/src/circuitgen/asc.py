from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path

from .parameters import ParameterSet
from .topology import ComponentContract, TopologyContract


GRID = 16
RAIL_Y = 80
GROUND_Y = 512


class LayoutError(ValueError):
    pass


@dataclass
class PositionedSymbol:
    component: ComponentContract
    x: int
    y: int
    rotation: str
    left_pin: tuple[int, int] | None = None
    right_pin: tuple[int, int] | None = None
    top_pin: tuple[int, int] | None = None
    bottom_pin: tuple[int, int] | None = None


def _ground(topology: TopologyContract) -> str:
    return topology.ports.get("ground", "0")


def _two_nets(component: ComponentContract) -> tuple[str, str]:
    if len(component.pins) != 2:
        raise LayoutError(
            f"{component.ref}: coordinate generator currently supports "
            "two-terminal components only"
        )
    return tuple(component.pins.values())  # type: ignore[return-value]


def _series_path(
    topology: TopologyContract,
    input_net: str,
    output_net: str,
    ground: str,
) -> list[ComponentContract]:
    adjacency: dict[str, list[tuple[str, ComponentContract]]] = {}
    for component in topology.components.values():
        if component.kind not in {"R", "C", "L"}:
            continue
        first, second = _two_nets(component)
        if first == ground or second == ground:
            continue
        adjacency.setdefault(first, []).append((second, component))
        adjacency.setdefault(second, []).append((first, component))

    queue: deque[tuple[str, list[ComponentContract]]] = deque([(input_net, [])])
    visited = {input_net}
    while queue:
        net, path = queue.popleft()
        for next_net, component in adjacency.get(net, []):
            if component in path:
                continue
            next_path = [*path, component]
            if next_net == output_net:
                return next_path
            if next_net not in visited:
                visited.add(next_net)
                queue.append((next_net, next_path))
    raise LayoutError(
        f"cannot infer a series path from {input_net!r} to {output_net!r}; "
        "provide a validated reference .asc for this topology"
    )


def _place_horizontal(component: ComponentContract, left: int, y: int) -> PositionedSymbol:
    if component.kind == "R":
        width = 80
        origin_x = left + 96
        origin_y = y - 16
        return PositionedSymbol(
            component=component,
            x=origin_x,
            y=origin_y,
            rotation="R90",
            left_pin=(left, y),
            right_pin=(left + width, y),
        )
    if component.kind == "C":
        width = 64
        origin_x = left + 64
        origin_y = y - 16
        return PositionedSymbol(
            component=component,
            x=origin_x,
            y=origin_y,
            rotation="R90",
            left_pin=(left, y),
            right_pin=(left + width, y),
        )
    if component.kind == "L":
        width = 80
        origin_x = left + 96
        origin_y = y - 16
        return PositionedSymbol(
            component=component,
            x=origin_x,
            y=origin_y,
            rotation="R90",
            left_pin=(left, y),
            right_pin=(left + width, y),
        )
    raise LayoutError(f"{component.ref}: unsupported series kind {component.kind}")


def _place_vertical(component: ComponentContract, x: int, top: int) -> PositionedSymbol:
    if component.kind == "C":
        span = 64
    elif component.kind in {"R", "L"}:
        span = 80
    else:
        raise LayoutError(f"{component.ref}: unsupported shunt kind {component.kind}")
    return PositionedSymbol(
        component=component,
        x=x - 16,
        y=top,
        rotation="R0",
        top_pin=(x, top),
        bottom_pin=(x, top + span),
    )


def _symbol_name(kind: str) -> str:
    return {
        "R": "res",
        "C": "cap",
        "L": "ind",
        "V": "voltage",
        "I": "current",
    }[kind]


def _wire(lines: list[str], first: tuple[int, int], second: tuple[int, int]) -> None:
    if first == second:
        return
    x1, y1 = first
    x2, y2 = second
    if x1 != x2 and y1 != y2:
        raise LayoutError(f"non-orthogonal wire requested: {first} -> {second}")
    if any(value % GRID != 0 for value in (x1, y1, x2, y2)):
        raise LayoutError(f"wire is off-grid: {first} -> {second}")
    lines.append(f"WIRE {x1} {y1} {x2} {y2}")


def generate_asc(topology: TopologyContract, parameters: ParameterSet) -> str:
    if len(topology.analyses) != 1:
        raise LayoutError("topology must declare exactly one active analysis")
    ground = _ground(topology)
    input_net = topology.ports.get("input")
    output_net = topology.ports.get("output")
    if not input_net or not output_net:
        raise LayoutError("topology ports must include input and output")

    source = next(
        (
            component
            for component in topology.components.values()
            if component.kind == "V"
            and set(component.pins.values()) == {input_net, ground}
        ),
        None,
    )
    if source is None:
        raise LayoutError("coordinate generator requires one input voltage source")

    path = _series_path(topology, input_net, output_net, ground)
    path_refs = {component.ref for component in path}
    shunt_components = [
        component
        for component in topology.components.values()
        if component.kind in {"R", "C", "L"}
        and component.ref not in path_refs
        and ground in component.pins.values()
    ]

    lines = ["Version 4.1", "SHEET 1 1200 800"]
    source_origin = (64, RAIL_Y - GRID)
    source_plus = (64, RAIL_Y)
    source_minus = (64, RAIL_Y + 80)
    _wire(lines, source_plus, (64, 32))
    lines.append("FLAG 64 32 IN")

    x_cursor = 176
    previous_right = source_plus
    node_positions: dict[str, int] = {input_net: x_cursor}
    symbols: list[PositionedSymbol] = []
    current_net = input_net
    for component in path:
        placed = _place_horizontal(component, x_cursor, RAIL_Y)
        symbols.append(placed)
        assert placed.left_pin is not None and placed.right_pin is not None
        _wire(lines, previous_right, placed.left_pin)
        current_net = next(
            net for net in component.pins.values() if net not in {current_net, ground}
        )
        node_positions[current_net] = placed.right_pin[0]
        previous_right = placed.right_pin
        x_cursor = placed.right_pin[0] + 96

    output_x = previous_right[0] + 144
    _wire(lines, previous_right, (output_x, RAIL_Y))
    lines.append(f"FLAG {previous_right[0] + 96} {RAIL_Y} OUT")

    ground_points: list[tuple[int, int]] = [(64, GROUND_Y)]
    _wire(lines, source_minus, (64, GROUND_Y))
    for index, component in enumerate(shunt_components):
        x = output_x + index * 96
        placed = _place_vertical(component, x, RAIL_Y)
        symbols.append(placed)
        assert placed.bottom_pin is not None
        _wire(lines, (x, RAIL_Y), (x, RAIL_Y))
        _wire(lines, placed.bottom_pin, (x, GROUND_Y))
        ground_points.append((x, GROUND_Y))

    for x, y in ground_points:
        lines.append(f"FLAG {x} {y} 0")

    lines.append(f"SYMBOL {_symbol_name(source.kind)} {source_origin[0]} {source_origin[1]} R0")
    lines.append(f"SYMATTR InstName {source.ref}")
    lines.append(f"SYMATTR Value {source.value or 'AC 1'}")
    for placed in symbols:
        component = placed.component
        lines.append(
            f"SYMBOL {_symbol_name(component.kind)} "
            f"{placed.x} {placed.y} {placed.rotation}"
        )
        lines.append(f"SYMATTR InstName {component.ref}")
        value = component.value or "{" + component.ref + "}"
        if "{" in value and component.ref not in parameters.parameters:
            raise LayoutError(f"{component.ref}: parameterized value has no parameter")
        lines.append(f"SYMATTR Value {value}")

    lines.append("TEXT 64 576 Left 2 !.include params.inc")
    lines.append(f"TEXT 64 608 Left 2 !{topology.analyses[0].command}")
    text = "\n".join(lines) + "\n"
    text.encode("ascii")
    return text


def write_asc(path: str | Path, content: str) -> Path:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="windows-1252", newline="\n")
    return output

