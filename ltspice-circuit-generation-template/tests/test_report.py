from __future__ import annotations

import json
import warnings

import numpy as np

from circuitgen.report import build_report_from_waveforms


def test_report_contains_only_requested_requirements_and_waveforms(tmp_path) -> None:
    requirements_path = tmp_path / "report-requirements.json"
    requirements_path.write_text(
        json.dumps(
            {
                "requirements": [
                    {
                        "id": "RQ-001",
                        "description": "gain at 1 kHz",
                        "probe": "V(OUT)",
                        "metric": "gain_db_at",
                        "at": 1000,
                        "pass": {"op": ">=", "value": -3},
                        "waveform_required": True,
                    },
                    {
                        "id": "RQ-002",
                        "description": "output peak",
                        "probe": "V(OUT)",
                        "metric": "abs_max",
                        "pass": {"op": "<=", "value": 5},
                        "waveform_required": True,
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    traces = {
        "frequency": np.array([100.0, 1000.0, 10000.0]),
        "V(OUT)": np.array([1.0, 1.0, 0.5], dtype=complex),
        "V(IN)": np.ones(3, dtype=complex),
    }
    output_dir = tmp_path / "report"

    summary = build_report_from_waveforms(
        traces=traces,
        requirements_path=requirements_path,
        output_dir=output_dir,
        title="RC low-pass",
        run_id="test-run",
    )

    html = (output_dir / "report.html").read_text(encoding="utf-8")
    assert "RQ-001" in html
    assert "RQ-002" in html
    assert "mean" not in html.casefold()
    assert (output_dir / "evidence" / "waveforms" / "RQ-001.svg").exists()
    assert (output_dir / "evidence" / "waveforms" / "RQ-002.svg").exists()
    assert summary["run_id"] == "test-run"
    assert all(item["passed"] for item in summary["requirements"])


def test_missing_required_trace_fails_report(tmp_path) -> None:
    requirements_path = tmp_path / "report-requirements.json"
    requirements_path.write_text(
        json.dumps(
            {
                "requirements": [
                    {
                        "id": "RQ-001",
                        "description": "missing",
                        "probe": "V(MISSING)",
                        "metric": "max",
                        "pass": {"op": ">", "value": 0},
                        "waveform_required": True,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    try:
        build_report_from_waveforms(
            traces={"time": np.array([0.0, 1.0])},
            requirements_path=requirements_path,
            output_dir=tmp_path / "report",
        )
    except ValueError as exc:
        assert "V(MISSING)" in str(exc)
    else:
        raise AssertionError("missing required trace must fail")


def test_complex_frequency_axis_is_rendered_without_complex_warning(tmp_path) -> None:
    requirements_path = tmp_path / "report-requirements.json"
    requirements_path.write_text(
        json.dumps(
            {
                "requirements": [
                    {
                        "id": "RQ-003",
                        "description": "gain",
                        "probe": "V(OUT)",
                        "metric": "gain_db_at",
                        "at": 1000,
                        "pass": {"op": ">=", "value": -3},
                        "waveform_required": True,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        build_report_from_waveforms(
            traces={
                "frequency": np.array([100.0, 1000.0], dtype=complex),
                "V(OUT)": np.array([1.0, 1.0], dtype=complex),
            },
            requirements_path=requirements_path,
            output_dir=tmp_path / "report",
        )

    assert not [item for item in caught if "ComplexWarning" in str(item.category)]

