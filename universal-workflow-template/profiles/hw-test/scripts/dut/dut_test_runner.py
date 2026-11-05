"""dut_test_runner.py — DUT 测试执行器（hw-test profile S7.dut 第三步）

前提: dut_probe.py 已 exit 0（固件版本已核对）。
读 specs/<feature>/dut-testcases.yaml → 逐用例执行 → 证据按用例归档
→ 汇总 summary.json + exit code。

证据不可变：重跑写入带时间戳的新证据目录。

用法:
  python dut_test_runner.py --config specs/<f>/dut-config.yaml \
      --cases specs/<f>/dut-testcases.yaml --evidence-dir specs/<f>/dut-evidence

退出码: 0=全 PASS  1=存在 FAIL  2=配置/环境错误
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import dut_console as dc

try:
    import yaml  # type: ignore
except ImportError:
    sys.stderr.write("[dut-runner] 缺少 PyYAML。安装: pip install pyyaml\n")
    raise


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--cases", required=True)
    ap.add_argument("--evidence-dir", required=True)
    args = ap.parse_args()

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    cases = yaml.safe_load(Path(args.cases).read_text(encoding="utf-8"))
    if not cases:
        print("[dut-runner] 测试清单为空", file=sys.stderr)
        return 2

    evidence_root = Path(args.evidence_dir)
    run_dir = evidence_root / time.strftime("run-%Y%m%d-%H%M%S")
    run_dir.mkdir(parents=True, exist_ok=True)

    ccfg = dc.ConsoleConfig(
        port=cfg.get("port", "auto"),
        baudrate=cfg.get("baudrate", 115200),
        error_patterns=cfg.get("monitor", {}).get(
            "error_patterns", dc.ConsoleConfig().error_patterns
        ),
    )

    console = dc.DutConsole(ccfg, run_dir)
    try:
        console.open()
    except Exception as exc:
        print(f"[dut-runner] FAIL-FAST: {exc}", file=sys.stderr)
        return 2

    summary: list[dict] = []
    overall = "PASS"
    try:
        for case in cases:
            cid = case["case"]
            hits_before = len(console.monitor_hits)
            result = _run_case(console, case)
            # 用例级监控命中归档（本轮新增部分）
            result["monitor_hits"] = console.monitor_hits[hits_before:]
            result_dir = run_dir / cid
            result_dir.mkdir(exist_ok=True)
            (result_dir / "result.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            verdict = result["verdict"]
            if verdict != "PASS":
                overall = "FAIL"
            print(f"[{cid}] {verdict} (ac={case.get('ac', '?')})")
            summary.append(result)
    finally:
        console.close()
        out = {
            "run": run_dir.name,
            "overall": overall,
            "total": len(summary),
            "passed": sum(1 for s in summary if s["verdict"] == "PASS"),
            "failed": sum(1 for s in summary if s["verdict"] == "FAIL"),
            "monitor_hits": console.monitor_hits,
            "cases": summary,
        }
        (evidence_root / "summary.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    print(
        f"[dut-runner] overall={overall} "
        f"pass={out['passed']}/{out['total']} summary={evidence_root / 'summary.json'}"
    )
    return 0 if overall == "PASS" else 1


def _run_case(console: dc.DutConsole, case: dict) -> dict:
    cid = case["case"]
    steps_out: list[dict] = []
    all_pass = True
    for step in case.get("steps", []):
        res = console.send_expect(
            step.get("send", ""),
            expect=step.get("expect", ""),
            expect_regex=step.get("expect_regex", ""),
            timeout_s=step.get("timeout_s"),
            retries=step.get("retries"),
        )
        steps_out.append(
            {
                "send": res.send,
                "expect": res.expect,
                "expect_regex": res.expect_regex,
                "got": res.got,
                "ms": res.ms,
                "pass": res.pass_,
            }
        )
        if not res.pass_:
            all_pass = False
    verdict = "PASS" if all_pass else "FAIL"
    if case.get("assert_all_pass", True) is False and verdict == "FAIL":
        verdict = "FAIL-EXPECTED"  # 负向用例：期望失败的场景
    return {
        "case": cid,
        "ac": case.get("ac"),
        "steps": steps_out,
        "verdict": verdict,
        "timestamps": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }


if __name__ == "__main__":
    sys.exit(main())
