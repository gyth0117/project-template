"""【交互优化】单步试参数，立刻出 HTML 报告 —— 手动调参就能看效果。

用法：
  # 直接给参数跑 + 出报告
  uv run python tools/run_iteration_report.py --r1 220000 --rd 4700

  # 用默认值（初始）
  uv run python tools/run_iteration_report.py

  # 读取 optimize 已生成的 opt_result.json 出最终报告
  uv run python tools/run_iteration_report.py --from-opt

  # 输出路径自定义
  uv run python tools/run_iteration_report.py --out simulations/trial.html
"""
import argparse
import os
import sys

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_ROOT)

# ⚠ 环境初始化必须在 import skidl 之前
from tools._envinit import setup_env  # noqa: E402
setup_env()

from tools.report import generate_report, generate_report_from_opt_files


def main():
    ap = argparse.ArgumentParser(description="单步试参 + 立即出 HTML 报告")
    ap.add_argument("--r1", type=float, default=220e3)
    ap.add_argument("--rd", type=float, default=4.7e3)
    ap.add_argument("--from-opt", action="store_true",
                    help="读 simulations/opt_result.json + opt_log.csv 出最终报告，而不是重跑仿真")
    ap.add_argument("--opt-log", type=str, default=None)
    ap.add_argument("--opt-json", type=str, default=None)
    ap.add_argument("--out", type=str, default=None,
                    help="报告输出路径，默认 simulations/report.html")
    ap.add_argument("--title", type=str, default=None)
    args = ap.parse_args()

    out_html = args.out or os.path.join(PROJ_ROOT, "simulations", "report.html")
    opt_csv = args.opt_log or os.path.join(PROJ_ROOT, "simulations", "opt_log.csv")
    opt_json = args.opt_json or os.path.join(PROJ_ROOT, "simulations", "opt_result.json")

    if args.from_opt:
        title = args.title or "电路优化最终报告（scipy Nelder-Mead）"
        out = generate_report_from_opt_files(opt_csv, opt_json,
                                             out_html=out_html, title=title)
    else:
        title = args.title or (
            f"单步试参 — R1={args.r1/1e3:.2f}kΩ  Rd={args.rd/1e3:.2f}kΩ")
        out = generate_report(args.r1, args.rd, title=title,
                              out_html=out_html,
                              opt_log_csv=opt_csv if os.path.exists(opt_csv) else None,
                              opt_result_json=opt_json if os.path.exists(opt_json) else None)

    print(f"\n{'='*60}")
    print(f"✓ 报告已生成: {out}")
    print(f"{'='*60}")
    print(f"请用浏览器打开上面的路径，或直接：")
    # 尝试自动用默认浏览器打开（仅 Windows）
    if os.name == "nt":
        try:
            os.startfile(out)  # noqa: attr-defined
            print(f"（已尝试自动打开默认浏览器）")
        except Exception:
            pass
    print()


if __name__ == "__main__":
    main()
