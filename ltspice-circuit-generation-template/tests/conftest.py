from __future__ import annotations


def rc_topology() -> dict:
    return {
        "schema_version": 1,
        "revision": "r001",
        "feature_id": "F001-rc-lowpass",
        "ports": {"input": "IN", "output": "OUT", "ground": "0"},
        "components": [
            {
                "ref": "V1",
                "kind": "V",
                "pins": {"P": "IN", "N": "0"},
                "value": "AC 1",
            },
            {
                "ref": "R1",
                "kind": "R",
                "pins": {"A": "IN", "B": "OUT"},
                "value": "{R1}",
            },
            {
                "ref": "C1",
                "kind": "C",
                "pins": {"A": "OUT", "B": "0"},
                "value": "{C1}",
            },
        ],
        "analyses": [
            {"type": "ac", "command": ".ac dec 100 10 100k"},
        ],
        "probes": ["V(IN)", "V(OUT)"],
    }


def rc_netlist() -> str:
    return """RC low-pass fixture
V1 IN 0 AC 1
R1 IN OUT {R1}
C1 OUT 0 {C1}
.ac dec 100 10 100k
.end
"""

