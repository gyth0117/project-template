from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .asc import generate_asc, write_asc
from .env import check_environment, default_ltspice_path
from .ltspice import LTspiceRunner
from .netlist import compare_netlist
from .parameters import load_parameters_file, write_params_inc
from .report import build_report_from_waveforms, collect_raw_traces
from .repair import RepairLedger
from .topology import TopologyContract
from .workflow import optimize_feature, run_feature


def _json_print(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="circuitgen",
        description="LTspice prototype circuit workflow",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="check LTspice and Python environment")
    check.add_argument("--ltspice", type=Path, default=None)
    check.add_argument("--allow-missing-ltspice", action="store_true")

    validate = subparsers.add_parser("validate", help="compare a netlist to a topology contract")
    validate.add_argument("--topology", required=True, type=Path)
    validate.add_argument("--netlist", required=True, type=Path)

    generate = subparsers.add_parser("generate", help="generate a parameterized .asc")
    generate.add_argument("--topology", required=True, type=Path)
    generate.add_argument("--params", required=True, type=Path)
    generate.add_argument("--out", required=True, type=Path)
    generate.add_argument("--params-inc", type=Path, default=None)

    run = subparsers.add_parser("run", help="run one feature and build a requirement report")
    run.add_argument("--topology", required=True, type=Path)
    run.add_argument("--params", required=True, type=Path)
    run.add_argument("--requirements", required=True, type=Path)
    run.add_argument("--run-dir", required=True, type=Path)
    run.add_argument("--asc", type=Path, default=None)
    run.add_argument("--ltspice", type=Path, default=None)
    run.add_argument("--timeout", type=float, default=120.0)

    report = subparsers.add_parser("report", help="build a report from an existing RAW file")
    report.add_argument("--raw", required=True, type=Path)
    report.add_argument("--requirements", required=True, type=Path)
    report.add_argument("--out", required=True, type=Path)
    report.add_argument("--title", default="Circuit Prototype Report")
    report.add_argument("--run-id", default="")

    optimize = subparsers.add_parser("optimize", help="optimize bounded parameters")
    optimize.add_argument("--topology", required=True, type=Path)
    optimize.add_argument("--params", required=True, type=Path)
    optimize.add_argument("--requirements", required=True, type=Path)
    optimize.add_argument("--config", required=True, type=Path)
    optimize.add_argument("--run-dir", required=True, type=Path)
    optimize.add_argument("--ltspice", type=Path, default=None)
    optimize.add_argument("--timeout", type=float, default=120.0)

    budget = subparsers.add_parser("budget", help="record or verify the three-repair ledger")
    budget_subparsers = budget.add_subparsers(dest="budget_command", required=True)
    verify_budget = budget_subparsers.add_parser("verify")
    verify_budget.add_argument("--ledger", required=True, type=Path)
    record_budget = budget_subparsers.add_parser("record")
    record_budget.add_argument("--ledger", required=True, type=Path)
    record_budget.add_argument("--budget-key", required=True)
    record_budget.add_argument("--attempt", required=True, type=int)
    record_budget.add_argument("--revision", required=True)
    record_budget.add_argument("--before-hash", default=None)
    record_budget.add_argument("--after-hash", required=True)
    record_budget.add_argument("--trigger", required=True)
    record_budget.add_argument("--hypothesis", required=True)
    record_budget.add_argument("--verification-json", default="{}")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            result = check_environment(
                ltspice_path=args.ltspice,
                require_ltspice=not args.allow_missing_ltspice,
            )
            _json_print(result)
            return 0 if result["ok"] else 1

        if args.command == "validate":
            topology = TopologyContract.load(args.topology)
            netlist = args.netlist.read_text(encoding="utf-8-sig")
            diff = compare_netlist(topology, netlist)
            _json_print({"ok": diff.ok, "issues": list(diff.issues)})
            return 0 if diff.ok else 1

        if args.command == "generate":
            topology = TopologyContract.load(args.topology)
            parameters = load_parameters_file(args.params)
            content = generate_asc(topology, parameters)
            write_asc(args.out, content)
            params_inc = args.params_inc or args.out.with_name("params.inc")
            write_params_inc(parameters, params_inc)
            _json_print(
                {
                    "ok": True,
                    "asc": str(args.out),
                    "params_inc": str(params_inc),
                    "topology_hash": topology.topology_hash,
                }
            )
            return 0

        if args.command == "run":
            result = run_feature(
                topology_path=args.topology,
                parameters_path=args.params,
                requirements_path=args.requirements,
                run_dir=args.run_dir,
                asc_path=args.asc,
                ltspice_path=args.ltspice or default_ltspice_path(),
                timeout=args.timeout,
            )
            _json_print(result)
            return 0

        if args.command == "report":
            raw_reader = LTspiceRunner.read_raw(args.raw)
            requirements = json.loads(
                args.requirements.read_text(encoding="utf-8")
            )
            probes = [
                str(item.get("probe"))
                for item in requirements.get("requirements", [])
                if item.get("probe")
            ]
            traces = collect_raw_traces(raw_reader, probes)
            summary = build_report_from_waveforms(
                traces=traces,
                requirements_path=args.requirements,
                output_dir=args.out,
                title=args.title,
                run_id=args.run_id,
            )
            _json_print(summary)
            return 0

        if args.command == "optimize":
            result = optimize_feature(
                topology_path=args.topology,
                parameters_path=args.params,
                requirements_path=args.requirements,
                config_path=args.config,
                run_dir=args.run_dir,
                ltspice_path=args.ltspice or default_ltspice_path(),
                timeout=args.timeout,
            )
            _json_print(result)
            return 0

        if args.command == "budget":
            if args.budget_command == "verify":
                entries = RepairLedger.verify(args.ledger)
                _json_print({"ok": True, "entries": len(entries)})
                return 0
            if args.budget_command == "record":
                ledger = RepairLedger(args.ledger, budget_key=args.budget_key)
                entry = ledger.record_attempt(
                    attempt=args.attempt,
                    revision=args.revision,
                    before_hash=args.before_hash,
                    after_hash=args.after_hash,
                    trigger=args.trigger,
                    hypothesis=args.hypothesis,
                    verification=json.loads(args.verification_json),
                )
                _json_print({"ok": True, "entry": entry})
                return 0
    except Exception as exc:
        print(f"circuitgen: {exc}", file=sys.stderr)
        return 1
    return 1

