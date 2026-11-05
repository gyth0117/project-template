from __future__ import annotations

import math
from typing import Any, Mapping

import numpy as np


def _real_values(values: np.ndarray) -> np.ndarray:
    array = np.asarray(values)
    if np.iscomplexobj(array):
        return np.abs(array)
    return array.astype(float)


def _value_at(x: np.ndarray, y: np.ndarray, location: float) -> complex | float:
    x_array = np.real(np.asarray(x))
    y_array = np.asarray(y)
    if x_array.size != y_array.size or x_array.size == 0:
        raise ValueError("waveform x and y must have the same non-zero length")
    if np.iscomplexobj(y_array):
        real = np.interp(location, x_array, y_array.real)
        imag = np.interp(location, x_array, y_array.imag)
        return complex(real, imag)
    return float(np.interp(location, x_array, y_array.astype(float)))


def _comparison(value: float, operator: str, expected: float) -> bool:
    if operator == ">":
        return value > expected
    if operator == ">=":
        return value >= expected
    if operator == "<":
        return value < expected
    if operator == "<=":
        return value <= expected
    if operator in {"=", "=="}:
        return math.isclose(value, expected, rel_tol=1e-9, abs_tol=1e-12)
    raise ValueError(f"unsupported comparison operator: {operator}")


def evaluate_requirement(
    requirement: Mapping[str, Any],
    x: np.ndarray,
    y: np.ndarray | None,
) -> dict[str, Any]:
    requirement_id = str(requirement.get("id", "RQ"))
    probe = str(requirement.get("probe", ""))
    metric = str(requirement.get("metric", "")).casefold()
    if y is None:
        raise ValueError(f"{requirement_id}: signal not found: {probe}")
    x_array = np.real(np.asarray(x))
    y_array = np.asarray(y)
    if x_array.size != y_array.size or x_array.size == 0:
        raise ValueError(f"{requirement_id}: empty or mismatched waveform")

    if metric in {"gain_db_at", "db_at"}:
        location = float(requirement["at"])
        sample = _value_at(x_array, y_array, location)
        magnitude = abs(complex(sample))
        if magnitude <= 0:
            raise ValueError(f"{requirement_id}: non-positive gain magnitude")
        value = 20.0 * math.log10(magnitude)
        unit = "dB"
    elif metric in {"value_at", "v_at"}:
        value = float(_value_at(x_array, y_array, float(requirement["at"])))
        unit = str(requirement.get("unit", ""))
    else:
        real = _real_values(y_array)
        if metric == "min":
            value = float(np.min(real))
        elif metric == "max":
            value = float(np.max(real))
        elif metric == "mean":
            value = float(np.mean(real))
        elif metric == "rms":
            value = float(np.sqrt(np.mean(np.square(real))))
        elif metric in {"pp", "peak_to_peak"}:
            value = float(np.max(real) - np.min(real))
        elif metric == "final":
            value = float(real[-1])
        elif metric == "abs_max":
            value = float(np.max(np.abs(real)))
        else:
            raise ValueError(f"{requirement_id}: unsupported metric {metric!r}")
        unit = str(requirement.get("unit", ""))

    condition = requirement.get("pass")
    if not isinstance(condition, Mapping):
        raise ValueError(f"{requirement_id}: missing pass condition")
    passed = _comparison(
        value,
        str(condition.get("op", ">=")),
        float(condition.get("value", 0)),
    )
    return {
        "id": requirement_id,
        "description": str(requirement.get("description", "")),
        "probe": probe,
        "metric": metric,
        "value": value,
        "unit": unit,
        "passed": passed,
        "waveform_required": bool(requirement.get("waveform_required", True)),
    }

