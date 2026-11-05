from __future__ import annotations

from circuitgen.workflow import build_run_manifest, score_requirements

from conftest import rc_topology
from circuitgen.topology import TopologyContract


def test_run_manifest_contains_hashes_and_versions(tmp_path) -> None:
    topology_path = tmp_path / "topology.json"
    params_path = tmp_path / "params.json"
    topology_path.write_text("{}", encoding="utf-8")
    params_path.write_text("{}", encoding="utf-8")
    topology = TopologyContract.from_dict(rc_topology())

    manifest = build_run_manifest(
        feature_id=topology.feature_id,
        topology=topology,
        topology_path=topology_path,
        parameters_path=params_path,
        asc_path=topology_path,
        netlist_path=params_path,
        raw_path=params_path,
        log_path=params_path,
        analysis="ac",
        return_code=0,
        ltspice_version="26.1.1",
        spicelib_version="1.6.4",
        report_summary=None,
    )

    assert manifest["feature_id"] == topology.feature_id
    assert manifest["topology_hash"] == topology.topology_hash
    assert manifest["hashes"]["topology"].startswith("sha256:")
    assert manifest["hashes"]["asc"].startswith("sha256:")
    assert manifest["return_code"] == 0


def test_optimizer_penalizes_any_failed_requirement() -> None:
    score = score_requirements(
        requirements=[
            {
                "id": "RQ-001",
                "value": -4.6,
                "passed": False,
            },
            {
                "id": "RQ-002",
                "value": -20.0,
                "passed": True,
            },
        ],
        objective_id="RQ-002",
        direction="minimize",
    )

    assert score >= 1_000_000

