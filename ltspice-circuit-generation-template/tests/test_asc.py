from __future__ import annotations

import re

from circuitgen.asc import generate_asc
from circuitgen.parameters import load_parameters
from circuitgen.topology import TopologyContract

from conftest import rc_topology


def test_generate_asc_contains_parameterized_rc_and_one_analysis() -> None:
    topology = TopologyContract.from_dict(rc_topology())
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1000, "min": 100, "max": 10000, "unit": "ohm"},
                "C1": {"value": 1e-7, "min": 1e-9, "max": 1e-5, "unit": "F"},
            }
        }
    )

    asc = generate_asc(topology, params)

    assert asc.startswith("Version 4.1")
    assert "SYMBOL voltage" in asc
    assert "SYMBOL res" in asc
    assert "SYMBOL cap" in asc
    assert "SYMATTR Value {R1}" in asc
    assert "SYMATTR Value {C1}" in asc
    assert "!.include params.inc" in asc
    assert "!.ac dec 100 10 100k" in asc
    assert asc.count("\n!.") + asc.count(" !.") == 2
    asc.encode("ascii")


def test_generated_wires_are_orthogonal_and_on_grid() -> None:
    topology = TopologyContract.from_dict(rc_topology())
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1000, "min": 100, "max": 10000, "unit": "ohm"},
                "C1": {"value": 1e-7, "min": 1e-9, "max": 1e-5, "unit": "F"},
            }
        }
    )

    asc = generate_asc(topology, params)
    wire_lines = [line for line in asc.splitlines() if line.startswith("WIRE ")]

    assert wire_lines
    for line in wire_lines:
        _, x1, y1, x2, y2 = line.split()
        coords = [int(x1), int(y1), int(x2), int(y2)]
        assert all(coord % 16 == 0 for coord in coords), line
        assert x1 == x2 or y1 == y2, line


def test_generated_asc_has_ground_flag() -> None:
    topology = TopologyContract.from_dict(rc_topology())
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1000, "min": 100, "max": 10000, "unit": "ohm"},
                "C1": {"value": 1e-7, "min": 1e-9, "max": 1e-5, "unit": "F"},
            }
        }
    )

    asc = generate_asc(topology, params)

    assert re.search(r"^FLAG -?\d+ -?\d+ 0$", asc, flags=re.MULTILINE)

