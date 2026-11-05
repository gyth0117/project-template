from __future__ import annotations

import json

import pytest

from circuitgen.repair import RepairBudgetExceeded, RepairLedger


def test_repair_budget_allows_initial_plus_three_attempts(tmp_path) -> None:
    ledger_path = tmp_path / "repair-ledger.jsonl"
    ledger = RepairLedger(ledger_path, budget_key="sha256:test")

    for attempt in range(4):
        before_hash = "sha256:initial" if attempt == 0 else f"sha256:{attempt - 1}"
        ledger.record_attempt(
            attempt=attempt,
            revision=f"r{attempt:03d}",
            before_hash=before_hash,
            after_hash=f"sha256:{attempt}",
            trigger="netlist-mismatch",
            hypothesis="wire attached to wrong pin",
            verification={"netlist": attempt < 3},
        )

    with pytest.raises(RepairBudgetExceeded):
        ledger.record_attempt(
            attempt=4,
            revision="r004",
            before_hash="sha256:3",
            after_hash="sha256:4",
            trigger="netlist-mismatch",
            hypothesis="try again",
            verification={"netlist": False},
        )

    entries = [
        json.loads(line)
        for line in ledger_path.read_text(encoding="utf-8").splitlines()
    ]
    assert [entry["attempt"] for entry in entries] == [0, 1, 2, 3]
    assert entries[0]["previous_entry_hash"] is None
    assert entries[1]["previous_entry_hash"] == entries[0]["entry_hash"]


def test_ledger_detects_tampering(tmp_path) -> None:
    ledger_path = tmp_path / "repair-ledger.jsonl"
    ledger = RepairLedger(ledger_path, budget_key="sha256:test")
    ledger.record_attempt(
        attempt=0,
        revision="r000",
        before_hash=None,
        after_hash="sha256:one",
        trigger="initial",
        hypothesis="initial candidate",
        verification={"netlist": False},
    )
    data = json.loads(ledger_path.read_text(encoding="utf-8"))
    data["after_hash"] = "sha256:tampered"
    ledger_path.write_text(json.dumps(data) + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match="hash chain"):
        RepairLedger.verify(ledger_path)

