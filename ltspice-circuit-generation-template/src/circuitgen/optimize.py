from __future__ import annotations

from typing import Callable, Mapping

from scipy.optimize import differential_evolution

from .parameters import ParameterSet


def optimize_parameters(
    parameters: ParameterSet,
    *,
    variable_names: list[str],
    evaluator: Callable[[dict[str, float]], float],
    maxiter: int = 20,
    popsize: int = 8,
    seed: int = 0,
    polish: bool = False,
) -> dict:
    lower, upper = parameters.bounds(variable_names)

    def objective(vector) -> float:
        candidate = parameters.with_values(
            {
                name: float(value)
                for name, value in zip(variable_names, vector)
            }
        )
        return float(evaluator(candidate.values()))

    result = differential_evolution(
        objective,
        bounds=list(zip(lower, upper)),
        maxiter=maxiter,
        popsize=popsize,
        seed=seed,
        polish=polish,
        updating="immediate",
    )
    best_values = parameters.with_values(
        {
            name: float(value)
            for name, value in zip(variable_names, result.x)
        }
    ).values()
    return {
        "best_values": best_values,
        "best_score": float(result.fun),
        "success": bool(result.success),
        "message": str(result.message),
        "iterations": int(result.nit),
        "evaluations": int(result.nfev),
    }

