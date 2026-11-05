from __future__ import annotations

import json

from circuitgen.cli import main

from conftest import rc_netlist, rc_topology


def test_validate_cli_accepts_matching_netlist(tmp_path, capsys) -> None:
    topology_path = tmp_path / "topology.json"
    netlist_path = tmp_path / "design.net"
    topology_path.write_text(json.dumps(rc_topology()), encoding="utf-8")
    netlist_path.write_text(rc_netlist(), encoding="utf-8")

    code = main(
        [
            "validate",
            "--topology",
            str(topology_path),
            "--netlist",
            str(netlist_path),
        ]
    )

    assert code == 0
    assert '"ok": true' in capsys.readouterr().out


def test_generate_cli_writes_asc_and_params(tmp_path) -> None:
    topology_path = tmp_path / "topology.json"
    params_path = tmp_path / "params.json"
    topology_path.write_text(json.dumps(rc_topology()), encoding="utf-8")
    params_path.write_text(
        json.dumps(
            {
                "parameters": {
                    "R1": {
                        "value": 1000,
                        "min": 100,
                        "max": 10000,
                        "unit": "ohm",
                    },
                    "C1": {
                        "value": 1e-7,
                        "min": 1e-9,
                        "max": 1e-5,
                        "unit": "F",
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    asc_path = tmp_path / "design.asc"
    params_inc = tmp_path / "params.inc"

    code = main(
        [
            "generate",
            "--topology",
            str(topology_path),
            "--params",
            str(params_path),
            "--out",
            str(asc_path),
            "--params-inc",
            str(params_inc),
        ]
    )

    assert code == 0
    assert asc_path.exists()
    assert params_inc.exists()


def test_budget_cli_records_and_verifies_ledger(tmp_path) -> None:
    ledger = tmp_path / "repair-ledger.jsonl"
    record_args = [
        "budget",
        "record",
        "--ledger",
        str(ledger),
        "--budget-key",
        "sha256:test",
        "--attempt",
        "0",
        "--revision",
        "r000",
        "--after-hash",
        "sha256:one",
        "--trigger",
        "initial",
        "--hypothesis",
        "initial candidate",
    ]

    assert main(record_args) == 0
    assert main(["budget", "verify", "--ledger", str(ledger)]) == 0
    assert ledger.exists()

