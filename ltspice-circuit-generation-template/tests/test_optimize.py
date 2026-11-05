from __future__ import annotations

import pytest

from circuitgen.optimize import optimize_parameters
from circuitgen.parameters import load_parameters


def test_optimizer_finds_quadratic_minimum() -> None:
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1.0, "min": 0.0, "max": 5.0, "unit": "ohm"},
            }
        }
    )

    result = optimize_parameters(
        params,
        variable_names=["R1"],
        evaluator=lambda values: (values["R1"] - 2.5) ** 2,
        maxiter=8,
        seed=3,
        polish=False,
    )

    assert result["best_values"]["R1"] == pytest.approx(2.5, abs=0.2)
    assert result["best_score"] < 0.1


def test_optimizer_requires_bounds() -> None:
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1.0, "unit": "ohm"},
            }
        }
    )

    with pytest.raises(ValueError, match="min and max"):
        optimize_parameters(
            params,
            variable_names=["R1"],
            evaluator=lambda values: values["R1"],
            maxiter=1,
        )

