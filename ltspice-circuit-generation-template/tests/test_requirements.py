from __future__ import annotations

import numpy as np

from circuitgen.requirements import evaluate_requirement


def test_ac_gain_requirement_returns_value_and_pass_state() -> None:
    requirement = {
        "id": "RQ-001",
        "description": "gain at 1 kHz",
        "probe": "V(OUT)",
        "metric": "gain_db_at",
        "at": 1000,
        "pass": {"op": ">=", "value": -3},
        "waveform_required": True,
    }

    result = evaluate_requirement(
        requirement,
        x=np.array([100.0, 1000.0, 10000.0]),
        y=np.array([1.0, 1.0, 0.5], dtype=complex),
    )

    assert result["value"] == 0.0
    assert result["passed"] is True


def test_missing_signal_requirement_fails_explicitly() -> None:
    requirement = {
        "id": "RQ-002",
        "description": "output max",
        "probe": "V(MISSING)",
        "metric": "max",
        "pass": {"op": ">", "value": 0},
        "waveform_required": True,
    }

    try:
        evaluate_requirement(requirement, x=np.array([0.0, 1.0]), y=None)
    except ValueError as exc:
        assert "V(MISSING)" in str(exc)
    else:
        raise AssertionError("missing signal must fail")

