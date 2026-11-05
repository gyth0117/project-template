"""dut_probe.py — DUT 连接探测（hw-test profile S7.dut 第一步）

读 specs/<feature>/dut-config.yaml → 连接串口 → 握手 → 读固件版本并核对。
版本不匹配或握手失败 = fail-fast (exit 2)，绝不进入测试执行。

用法:
  python dut_probe.py --config specs/<feature>/dut-config.yaml [--evidence-dir specs/<feature>/dut-evidence]

退出码: 0=探测通过  2=fail-fast（配置/版本/握手问题）  3=串口缺失
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import dut_console as dc

try:
    import yaml  # type: ignore
except ImportError:
    sys.stderr.write("[dut-probe] 缺少 PyYAML。安装: pip install pyyaml\n")
    raise


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="dut-config.yaml 路径")
    ap.add_argument("--evidence-dir", default=None)
    args = ap.parse_args()

    cfg_path = Path(args.config)
    if not cfg_path.exists():
        print(f"[dut-probe] 配置不存在: {cfg_path}", file=sys.stderr)
        return 2
    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))

    evidence_dir = Path(args.evidence_dir or cfg_path.parent / "dut-evidence")
    evidence_dir.mkdir(parents=True, exist_ok=True)

    hs = raw.get("handshake", {})
    ccfg = dc.ConsoleConfig(
        port=raw.get("port", "auto"),
        baudrate=raw.get("baudrate", 115200),
        error_patterns=raw.get("monitor", {}).get(
            "error_patterns", dc.ConsoleConfig().error_patterns
        ),
    )

    report: dict = {"probe": "running", "config": str(cfg_path)}

    console = dc.DutConsole(ccfg, evidence_dir / "probe")
    try:
        console.open()
    except Exception as exc:  # 串口不存在/被占用
        report.update({"probe": "failed", "reason": f"open: {exc}"})
        _dump(evidence_dir / "probe.json", report)
        print(f"[dut-probe] FAIL-FAST: {exc}", file=sys.stderr)
        return 3 if "未发现" in str(exc) or "多个串口" in str(exc) else 2

    try:
        # ① 握手
        res = console.send_expect(
            hs.get("send", ""),
            expect=hs.get("expect", ""),
            timeout_s=hs.get("timeout_s", 3),
        )
        if not res.pass_:
            report.update(
                {
                    "probe": "failed",
                    "reason": f"handshake: send={res.send!r} got={res.got!r}",
                }
            )
            _dump(evidence_dir / "probe.json", report)
            print("[dut-probe] FAIL-FAST: 握手失败", file=sys.stderr)
            return 2

        # ② 固件版本核对
        ver_cmd = raw.get("firmware_cmd", "VERSION?")
        res = console.send_expect(ver_cmd)
        expected = str(raw.get("firmware_version", ""))
        got = res.got.strip()
        if expected and expected not in got:
            report.update(
                {
                    "probe": "failed",
                    "reason": f"firmware mismatch: expect~{expected!r} got={got!r}",
                }
            )
            _dump(evidence_dir / "probe.json", report)
            print(
                f"[dut-probe] FAIL-FAST: 固件版本不匹配 "
                f"(期望含 {expected!r}, 实测 {got!r})",
                file=sys.stderr,
            )
            return 2

        report.update(
            {
                "probe": "passed",
                "port": console.cfg.port,
                "baudrate": console.cfg.baudrate,
                "firmware": got,
                "monitor_hits": console.monitor_hits,
            }
        )
        _dump(evidence_dir / "probe.json", report)
        print(f"[dut-probe] PASSED firmware={got!r}")
        return 0
    finally:
        console.close()


def _dump(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
