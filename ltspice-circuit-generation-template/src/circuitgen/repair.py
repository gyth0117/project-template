from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping


class RepairBudgetExceeded(RuntimeError):
    pass


def _hash_entry(entry: Mapping[str, Any]) -> str:
    payload = {key: value for key, value in entry.items() if key != "entry_hash"}
    blob = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return "sha256:" + hashlib.sha256(blob).hexdigest()


class RepairLedger:
    def __init__(self, path: str | Path, budget_key: str) -> None:
        self.path = Path(path)
        self.budget_key = budget_key
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _entries(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [
            json.loads(line)
            for line in self.path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def record_attempt(
        self,
        *,
        attempt: int,
        revision: str,
        before_hash: str | None,
        after_hash: str,
        trigger: str,
        hypothesis: str,
        verification: Mapping[str, Any],
    ) -> dict[str, Any]:
        entries = self._entries()
        self._verify_entries(entries)
        expected_attempt = len(entries)
        if expected_attempt > 3:
            raise RepairBudgetExceeded(
                f"repair budget exhausted for {self.budget_key}; human handoff required"
            )
        if attempt != expected_attempt:
            raise ValueError(
                f"attempt must be contiguous: expected {expected_attempt}, got {attempt}"
            )
        if attempt > 3:
            raise RepairBudgetExceeded(
                f"attempt {attempt} exceeds the maximum of three repairs"
            )
        if attempt > 0:
            previous_after = entries[-1]["after_hash"]
            if before_hash != previous_after:
                raise ValueError(
                    "before hash must match the previous attempt after hash"
                )
        entry: dict[str, Any] = {
            "budget_key": self.budget_key,
            "attempt": attempt,
            "revision": revision,
            "before_hash": before_hash,
            "after_hash": after_hash,
            "trigger": trigger,
            "hypothesis": hypothesis,
            "verification": dict(verification),
            "previous_entry_hash": entries[-1]["entry_hash"] if entries else None,
        }
        entry["entry_hash"] = _hash_entry(entry)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(entry, ensure_ascii=True, sort_keys=True) + "\n")
        return entry

    @staticmethod
    def _verify_entries(entries: list[dict[str, Any]]) -> None:
        previous: str | None = None
        for index, entry in enumerate(entries):
            if entry.get("attempt") != index:
                raise ValueError("hash chain invalid: non-contiguous attempt")
            if entry.get("previous_entry_hash") != previous:
                raise ValueError("hash chain invalid: previous hash mismatch")
            expected_hash = _hash_entry(entry)
            if entry.get("entry_hash") != expected_hash:
                raise ValueError("hash chain invalid: entry hash mismatch")
            previous = str(entry["entry_hash"])

    @classmethod
    def verify(cls, path: str | Path) -> list[dict[str, Any]]:
        ledger_path = Path(path)
        if not ledger_path.exists():
            return []
        entries = [
            json.loads(line)
            for line in ledger_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls._verify_entries(entries)
        return entries

