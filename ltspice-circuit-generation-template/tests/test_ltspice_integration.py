from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from circuitgen.asc import generate_asc, write_asc
from circuitgen.ltspice import LTspiceRunner
from circuitgen.parameters import load_parameters, write_params_inc
from circuitgen.topology import TopologyContract
from circuitgen.workflow import run_feature

from conftest import rc_topology


LTSPICE = Path(r"C:\Program Files\ADI\LTspice\LTspice.exe")


@pytest.mark.integration
@pytest.mark.skipif(
    os.environ.get("CIRCUITGEN_RUN_LTSPICE") != "1"
    or not LTSPICE.exists()
    or shutil.which("uv") is None,
    reason="set CIRCUITGEN_RUN_LTSPICE=1 on a machine with LTspice",
)
def test_rc_example_generates_netlist_and_ac_raw(tmp_path) -> None:
    topology = TopologyContract.from_dict(rc_topology())
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1000, "min": 100, "max": 10000, "unit": "ohm"},
                "C1": {"value": 1e-7, "min": 1e-9, "max": 1e-5, "unit": "F"},
            }
        }
    )
    asc_path = tmp_path / "design.asc"
    write_asc(asc_path, generate_asc(topology, params))
    write_params_inc(params, tmp_path / "params.inc")

    result = LTspiceRunner(LTSPICE).run_asc(asc_path)

    assert result.return_code == 0
    assert result.raw_path.exists()
    assert result.log_path.exists()


@pytest.mark.integration
@pytest.mark.skipif(
    os.environ.get("CIRCUITGEN_RUN_LTSPICE") != "1"
    or not LTSPICE.exists()
    or shutil.which("uv") is None,
    reason="set CIRCUITGEN_RUN_LTSPICE=1 on a machine with LTspice",
)
def test_run_feature_creates_report_with_requested_waveform(tmp_path) -> None:
    topology_path = tmp_path / "topology.json"
    params_path = tmp_path / "params.json"
    requirements_path = tmp_path / "report-requirements.json"
    topology_path.write_text(
        __import__("json").dumps(rc_topology()),
        encoding="utf-8",
    )
    params_path.write_text(
        __import__("json").dumps(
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
    requirements_path.write_text(
        __import__("json").dumps(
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
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    result = run_feature(
        topology_path=topology_path,
        parameters_path=params_path,
        requirements_path=requirements_path,
        run_dir=tmp_path / "run",
        ltspice_path=LTSPICE,
        timeout=60,
    )

    assert result["report"]["all_passed"] is True
    assert (tmp_path / "run" / "report" / "report.html").exists()
    assert (
        tmp_path / "run" / "report" / "evidence" / "waveforms" / "RQ-001.svg"
    ).exists()

