from __future__ import annotations

from circuitgen.netlist import compare_netlist
from circuitgen.topology import TopologyContract

from conftest import rc_netlist, rc_topology


def test_matching_netlist_passes_contract() -> None:
    topology = TopologyContract.from_dict(rc_topology())

    diff = compare_netlist(topology, rc_netlist())

    assert diff.ok, diff.issues


def test_extra_component_is_reported() -> None:
    topology = TopologyContract.from_dict(rc_topology())
    netlist = rc_netlist().replace(".end", "R2 OUT 0 10k\n.end")

    diff = compare_netlist(topology, netlist)

    assert not diff.ok
    assert any("R2" in issue and "unexpected" in issue for issue in diff.issues)


def test_ordered_transistor_pins_cannot_be_swapped() -> None:
    topology_data = rc_topology()
    topology_data["components"].append(
        {
            "ref": "M1",
            "kind": "M",
            "pins": {"D": "OUT", "G": "IN", "S": "0", "B": "0"},
            "model": "NMOS",
        }
    )
    topology = TopologyContract.from_dict(topology_data)
    netlist = rc_netlist().replace(
        ".end",
        "M1 0 IN OUT 0 NMOS\n.end",
    )

    diff = compare_netlist(topology, netlist)

    assert not diff.ok
    assert any("M1" in issue and "pins" in issue for issue in diff.issues)

