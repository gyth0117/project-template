from __future__ import annotations

import hashlib
import importlib.metadata
import json
import shutil
from pathlib import Path
from typing import Any

from .asc import generate_asc, write_asc
from .ltspice import LTspiceRunner
from .netlist import compare_netlist
from .parameters import load_parameters_file, write_params_inc
from .optimize import optimize_parameters
from .report import build_report_from_waveforms, collect_raw_traces
from .topology import TopologyContract


def hash_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def _spicelib_version() -> str:
    try:
        return importlib.metadata.version("spicelib")
    except importlib.metadata.PackageNotFoundError:
        return "missing"


def _ltspice_version(path: str | Path) -> str:
    executable = Path(path)
    if not executable.exists():
        return "missing"
    try:
        import ctypes
        from ctypes import wintypes

        version = ctypes.windll.version
        size = version.GetFileVersionInfoSizeW(str(executable), None)
        if not size:
            return "unknown"
        buffer = ctypes.create_string_buffer(size)
        if not version.GetFileVersionInfoW(
            str(executable),
            0,
            size,
            buffer,
        ):
            return "unknown"
        value = ctypes.c_void_p()
        length = wintypes.UINT()
        if not version.VerQueryValueW(
            buffer,
            "\\",
            ctypes.byref(value),
            ctypes.byref(length),
        ):
            return "unknown"
        data = ctypes.cast(value, ctypes.POINTER(wintypes.DWORD))
        ms, ls = data[2], data[3]
        return f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"
    except (AttributeError, OSError):
        return "unknown"


def build_run_manifest(
    *,
    feature_id: str,
    topology: TopologyContract,
    topology_path: str | Path,
    parameters_path: str | Path,
    asc_path: str | Path,
    netlist_path: str | Path,
    raw_path: str | Path,
    log_path: str | Path,
    analysis: str,
    return_code: int,
    ltspice_version: str,
    spicelib_version: str,
    report_summary: dict[str, Any] | None,
) -> dict[str, Any]:
    files = {
        "topology": topology_path,
        "parameters": parameters_path,
        "asc": asc_path,
        "netlist": netlist_path,
        "raw": raw_path,
        "log": log_path,
    }
    return {
        "feature_id": feature_id,
        "topology_revision": topology.revision,
        "topology_hash": topology.topology_hash,
        "analysis": analysis,
        "return_code": return_code,
        "ltspice_version": ltspice_version,
        "spicelib_version": spicelib_version,
        "hashes": {
            name: hash_file(path)
            for name, path in files.items()
            if Path(path).exists()
        },
        "report": report_summary,
    }


def run_feature(
    *,
    topology_path: str | Path,
    parameters_path: str | Path,
    requirements_path: str | Path,
    run_dir: str | Path,
    ltspice_path: str | Path,
    asc_path: str | Path | None = None,
    timeout: float = 120.0,
) -> dict[str, Any]:
    topology = TopologyContract.load(topology_path)
    parameters = load_parameters_file(parameters_path)
    output = Path(run_dir)
    output.mkdir(parents=True, exist_ok=True)
    design_path = output / "design.asc"
    if asc_path is None:
        write_asc(design_path, generate_asc(topology, parameters))
    else:
        shutil.copyfile(Path(asc_path), design_path)
    write_params_inc(parameters, output / "params.inc")

    runner = LTspiceRunner(ltspice_path, timeout=timeout)
    result = runner.run_asc(design_path)
    if result.return_code != 0:
        raise RuntimeError(
            f"LTspice returned {result.return_code}; see {result.log_path}"
        )

    netlist_text = result.netlist_path.read_text(encoding="utf-8-sig")
    diff = compare_netlist(topology, netlist_text)
    if not diff.ok:
        raise ValueError(
            "generated netlist does not match topology contract: "
            + "; ".join(diff.issues)
        )

    raw_reader = runner.read_raw(result.raw_path)
    requirements_data = json.loads(
        Path(requirements_path).read_text(encoding="utf-8")
    )
    probes = [
        str(item.get("probe", ""))
        for item in requirements_data.get("requirements", [])
        if item.get("probe")
    ]
    traces = collect_raw_traces(raw_reader, probes)
    report_summary = build_report_from_waveforms(
        traces=traces,
        requirements_path=requirements_path,
        output_dir=output / "report",
        title=f"{topology.feature_id} Prototype Report",
        run_id=output.name,
    )
    manifest = build_run_manifest(
        feature_id=topology.feature_id,
        topology=topology,
        topology_path=topology_path,
        parameters_path=parameters_path,
        asc_path=design_path,
        netlist_path=result.netlist_path,
        raw_path=result.raw_path,
        log_path=result.log_path,
        analysis=topology.analyses[0].type if topology.analyses else "unknown",
        return_code=result.return_code,
        ltspice_version=_ltspice_version(ltspice_path),
        spicelib_version=_spicelib_version(),
        report_summary=report_summary,
    )
    (output / "run-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "run_dir": str(output),
        "netlist": str(result.netlist_path),
        "raw": str(result.raw_path),
        "log": str(result.log_path),
        "report": report_summary,
        "manifest": str(output / "run-manifest.json"),
    }


def _objective_score(value: float, direction: str) -> float:
    normalized = direction.casefold()
    if normalized == "maximize":
        return -float(value)
    if normalized == "minimize":
        return float(value)
    raise ValueError(f"unsupported optimization direction: {direction}")


def score_requirements(
    *,
    requirements: list[dict[str, Any]],
    objective_id: str,
    direction: str,
) -> float:
    failed = [item for item in requirements if not bool(item.get("passed"))]
    if failed:
        return 1_000_000.0 + float(len(failed))
    objective = next(
        (item for item in requirements if item.get("id") == objective_id),
        None,
    )
    if objective is None:
        raise ValueError(f"objective requirement not found: {objective_id}")
    return _objective_score(float(objective["value"]), direction)


def optimize_feature(
    *,
    topology_path: str | Path,
    parameters_path: str | Path,
    requirements_path: str | Path,
    config_path: str | Path,
    run_dir: str | Path,
    ltspice_path: str | Path,
    timeout: float = 120.0,
) -> dict[str, Any]:
    parameters = load_parameters_file(parameters_path)
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    variables = [str(name) for name in config.get("variables", [])]
    if not variables:
        raise ValueError("optimization config has no variables")
    requirement_id = str(config["requirement_id"])
    direction = str(config.get("direction", "maximize"))
    output = Path(run_dir)
    output.mkdir(parents=True, exist_ok=True)
    iteration_log = output / "iterations.jsonl"

    def evaluator(values: dict[str, float]) -> float:
        iteration = sum(
            1
            for path in output.iterdir()
            if path.is_dir() and path.name.startswith("iter-")
        )
        iteration_dir = output / f"iter-{iteration:04d}"
        iteration_dir.mkdir(parents=True, exist_ok=True)
        candidate_json = iteration_dir / "params.json"
        candidate_json.write_text(
            json.dumps(
                {
                    "parameters": {
                        name: {
                            "value": value,
                            "min": parameters.parameters[name].minimum,
                            "max": parameters.parameters[name].maximum,
                            "unit": parameters.parameters[name].unit,
                        }
                        for name, value in values.items()
                    }
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        try:
            result = run_feature(
                topology_path=topology_path,
                parameters_path=candidate_json,
                requirements_path=requirements_path,
                run_dir=iteration_dir,
                ltspice_path=ltspice_path,
                timeout=timeout,
            )
            summary = result["report"]
            score = score_requirements(
                requirements=summary["requirements"],
                objective_id=requirement_id,
                direction=direction,
            )
            record = {
                "iteration": iteration,
                "params": values,
                "requirements": summary["requirements"],
                "score": score,
                "ok": True,
            }
        except Exception as exc:
            score = 1.0e12
            record = {
                "iteration": iteration,
                "params": values,
                "score": score,
                "ok": False,
                "error": str(exc),
            }
        with iteration_log.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return score

    optimization = optimize_parameters(
        parameters,
        variable_names=variables,
        evaluator=evaluator,
        maxiter=int(config.get("maxiter", 20)),
        popsize=int(config.get("popsize", 8)),
        seed=int(config.get("seed", 0)),
        polish=bool(config.get("polish", False)),
    )
    best_params = optimization["best_values"]
    best_params_path = output / "best-params.json"
    best_params_path.write_text(
        json.dumps(
            {
                "parameters": {
                    name: {
                        "value": value,
                        "min": parameters.parameters[name].minimum,
                        "max": parameters.parameters[name].maximum,
                        "unit": parameters.parameters[name].unit,
                    }
                    for name, value in best_params.items()
                }
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    final_dir = output / "final"
    final = run_feature(
        topology_path=topology_path,
        parameters_path=best_params_path,
        requirements_path=requirements_path,
        run_dir=final_dir,
        ltspice_path=ltspice_path,
        timeout=timeout,
    )
    result = {
        "optimization": optimization,
        "best_params": str(best_params_path),
        "final_run": final,
    }
    (output / "optimization-result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return result

