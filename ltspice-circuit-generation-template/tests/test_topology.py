from __future__ import annotations

from circuitgen.topology import TopologyContract

from conftest import rc_topology


def test_topology_normalizes_ground_aliases_for_hash() -> None:
    upper = TopologyContract.from_dict(rc_topology())
    lowered = rc_topology()
    for component in lowered["components"]:
        component["pins"] = {
            pin: "GND" if net == "0" else net
            for pin, net in component["pins"].items()
        }

    lower = TopologyContract.from_dict(lowered)

    assert upper.topology_hash == lower.topology_hash
    assert upper.components["V1"].pins["N"] == "0"


def test_topology_rejects_duplicate_references() -> None:
    data = rc_topology()
    data["components"].append(dict(data["components"][1]))

    try:
        TopologyContract.from_dict(data)
    except ValueError as exc:
        assert "duplicate" in str(exc).lower()
    else:
        raise AssertionError("duplicate references must fail")

