"""【模板】scipy 参数优化脚本 —— 最大化/最小化设计指标。

本模板以"最大化 BSS138W CS 放大器中频增益，调整 R1/Rd"为例。
新工程替换 objective() 和 simulate() 即可。

新工程做法：
  1. 复制本文件 → tools/optimize_your_params.py
  2. 改 import：from circuits.your_circuit_skidl import simulate, set_sim_log_path
     （simulate() 是你在 your_circuit_skidl.py 里改写好的评估函数）
  3. 改 BOUNDS / X0 / MAXITER（搜索范围、初始点、最大迭代）
  4. 改 objective() 里的指标提取和约束（penalty）
  5. 改 regenerate_schematic() 里的 sch_name 和验证逻辑
  6. 改 CSV 表头字段（set_sim_log_path 的 header_fields）

⚠ 关键点：
  - Nelder-Mead 不直接支持边界，用 _clamp() 手动 clamp
  - 约束用惩罚项（软约束），不要 throw（会让优化器卡住）
  - 加 --regen-only 模式：跳过优化，用已有 opt_result.json 重生原理图
  - generate_schematic 必须传 top_name（踩坑 #12）

运行：
  uv run python tools/optimize_template.py             # 完整优化（~99s）
  uv run python tools/optimize_template.py --regen-only  # 跳过优化，重生原理图+验证
"""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize

# 项目根目录
PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_ROOT)
os.chdir(PROJ_ROOT)

# ⚠ 必须在 import skidl 之前调用
from tools._envinit import setup_env  # noqa: E402
setup_env()

# 【电路专属】改这里：import 你的电路
from circuits.example_amp_skidl import (  # noqa: E402
    build_example_amp_skidl, export_spice, simulate,
)
from circuits.spice_utils import set_sim_log_path  # noqa: E402
import skidl  # noqa: E402
from skidl import set_default_tool, KICAD10  # noqa: E402
set_default_tool(KICAD10)


# ========================== 优化配置 ==========================
# 【电路专属】改这里：参数搜索范围、初始点
BOUNDS = [(50e3, 800e3), (1e3, 15e3)]   # [(R1_min, R1_max), (Rd_min, Rd_max)]
X0 = np.array([220e3, 4.7e3])           # 初始点（默认参数）
MAXITER = 40                            # Nelder-Mead simplex 更新次数
SAT_PENALTY = 1e4                       # 约束违规惩罚强度
GAIN_FALLBACK = 1e-6                    # 仿真失败时的回退值

OUT_DIR = os.path.join(PROJ_ROOT, "simulations")
LOG_CSV = os.path.join(OUT_DIR, "opt_log.csv")
RESULT_JSON = os.path.join(OUT_DIR, "opt_result.json")

# CSV 表头（与 simulate() 里 append_log_row 的字段对应）
CSV_HEADER = ["iter", "r1", "rd", "v_vdd", "v_gate", "v_drain",
              "v_src", "v_out", "vgs", "vds", "sat_ok",
              "gain_1k", "gain_db", "f_minus3db", "ret_op", "ret_ac"]

_iter_counter = {"n": 0}


def _clamp(x: np.ndarray) -> np.ndarray:
    """把参数 clamp 到 BOUNDS 内（Nelder-Mead 不直接支持边界）。"""
    return np.array([min(max(x[i], BOUNDS[i][0]), BOUNDS[i][1])
                     for i in range(len(x))])


def objective(x: np.ndarray) -> float:
    """目标函数：返回 -gain + penalty（scipy 做 minimize，最大化增益取负）。

    【电路专属】改这里：
      - 指标名（gain_1k → your_metric）
      - 约束条件（sat_ok/vgs/vds → 你的工作区约束）
      - 惩罚项设计
    """
    x = _clamp(x)
    r1, rd = float(x[0]), float(x[1])

    _iter_counter["n"] += 1
    iter_id = _iter_counter["n"]

    res = simulate(r1=r1, rd=rd, iter_id=iter_id, log=True)

    # 仿真失败：极大惩罚
    if res["ret_op"] != 0 or res["ret_ac"] != 0:
        return 1e6

    gain = max(res["gain_1k"], GAIN_FALLBACK)

    # 【电路专属】饱和区约束 —— 新工程改成你的约束
    penalty = 0.0
    if not res["sat_ok"]:
        if res["vgs"] is not None and res["vgs"] <= 1.3:
            penalty += SAT_PENALTY * (1.3 - res["vgs"]) * 10
        if res["vgs"] is not None and res["vds"] is not None:
            over_voltage = (res["vgs"] - 1.3) - res["vds"]
            if over_voltage > 0:
                penalty += SAT_PENALTY * over_voltage * 10
    if res["vds"] is not None and res["vds"] < 0.5:
        penalty += SAT_PENALTY * (0.5 - res["vds"]) * 5

    cost = -gain + penalty
    return cost


def callback(xk: np.ndarray) -> bool:
    """scipy 每次迭代后调用（日志已在 simulate() 内打印）。"""
    return False


# ========================== 主流程 ==========================
def run_optimization():
    os.makedirs(OUT_DIR, exist_ok=True)

    print("=" * 70)
    print("scipy 优化：最大化中频增益（调整 R1, Rd）")
    print("=" * 70)
    print(f"  变量：R1 ∈ [{BOUNDS[0][0]/1e3:.0f}k, {BOUNDS[0][1]/1e3:.0f}k], "
          f"Rd ∈ [{BOUNDS[1][0]/1e3:.1f}k, {BOUNDS[1][1]/1e3:.1f}k]")
    print(f"  初始点：R1={X0[0]/1e3:.1f}k, Rd={X0[1]/1e3:.2f}k")
    print(f"  方法：Nelder-Mead, maxiter={MAXITER}")
    print(f"  日志 CSV：{LOG_CSV}")
    print("\n---- 初始点评估 ----")

    # 启用 CSV 日志（表头自定义）
    set_sim_log_path(LOG_CSV, header_fields=CSV_HEADER)

    t0 = time.time()
    initial_cost = objective(X0)
    print(f"  初始 cost = {initial_cost:.4f}  (耗时 {time.time()-t0:.1f}s)")
    print("\n---- 开始优化 ----")

    t_opt_start = time.time()
    result = minimize(
        objective,
        x0=X0,
        method="Nelder-Mead",
        callback=callback,
        options={
            "maxiter": MAXITER,
            "xatol": 1e-3,    # 参数收敛阈值
            "fatol": 1e-3,    # 函数值收敛阈值
            "disp": True,
        },
    )
    elapsed = time.time() - t_opt_start

    x_opt = _clamp(result.x)
    r1_opt, rd_opt = float(x_opt[0]), float(x_opt[1])
    print("\n---- 优化结束 ----")
    print(f"  总评估次数: {_iter_counter['n']}")
    print(f"  优化耗时: {elapsed:.1f}s")
    print(f"  收敛状态: {result.message}")
    print(f"  最优参数: R1 = {r1_opt/1e3:.3f} kΩ,  Rd = {rd_opt/1e3:.3f} kΩ")

    # 最优参数下再评估一次
    print("\n---- 最优参数下的仿真结果 ----")
    best = simulate(r1=r1_opt, rd=rd_opt, iter_id=_iter_counter["n"] + 1, log=True)
    initial = simulate(r1=X0[0], rd=X0[1], iter_id=_iter_counter["n"] + 2, log=True)

    print("\n---- 优化前后对比 ----")
    print(f"  R1:        {X0[0]/1e3:8.3f}k  →  {r1_opt/1e3:8.3f}k")
    print(f"  Rd:        {X0[1]/1e3:8.3f}k  →  {rd_opt/1e3:8.3f}k")
    print(f"  增益@1kHz: {initial['gain_1k']:8.3f}  →  {best['gain_1k']:8.3f} V/V")
    print(f"  增益(dB):  {initial['gain_db']:8.2f}  →  {best['gain_db']:8.2f} dB")
    delta_db = best["gain_db"] - initial["gain_db"]
    print(f"  增益提升:  {delta_db:+.2f} dB  "
          f"({(best['gain_1k']/initial['gain_1k'] - 1)*100:+.1f}%)")

    # 保存结果 JSON
    result_data = {
        "method": "Nelder-Mead",
        "initial": {"r1": float(X0[0]), "rd": float(X0[1]),
                    "gain_1k": initial["gain_1k"], "gain_db": initial["gain_db"]},
        "optimal": {"r1": r1_opt, "rd": rd_opt,
                    "gain_1k": best["gain_1k"], "gain_db": best["gain_db"]},
        "improvement_db": delta_db,
        "n_evaluations": _iter_counter["n"],
        "elapsed_sec": elapsed,
        "converged": result.success,
        "message": result.message,
    }
    with open(RESULT_JSON, "w") as f:
        json.dump(result_data, f, indent=2, ensure_ascii=False)
    print(f"\n  结果已保存：{RESULT_JSON}")
    print(f"  迭代日志：{LOG_CSV}")

    return r1_opt, rd_opt, best


def regenerate_schematic(r1_opt: float, rd_opt: float):
    """用优化后参数重新生成 .kicad_sch / .net / .sp 文件。"""
    print("\n" + "=" * 70)
    print("用优化后参数重新生成 KiCad 原理图 + SPICE netlist")
    print("=" * 70)

    # 【电路专属】改 build 函数名
    circ = build_example_amp_skidl(r1=r1_opt, rd=rd_opt)

    out_dir = os.path.join(PROJ_ROOT, "circuits")

    # KiCad 网表
    net_path = os.path.join(out_dir, "example_amp_kicad.net")
    circ.generate_netlist(file_=net_path)
    print(f"  ✓ {net_path}")

    # KiCad 原理图
    # ⚠ 必须传 top_name（踩坑 #12）
    sch_name = "example_amp_skidl"
    sch_path = os.path.join(out_dir, sch_name + ".kicad_sch")
    if os.path.exists(sch_path):
        os.remove(sch_path)
    circ.generate_schematic(filepath=out_dir, top_name=sch_name)
    print(f"  ✓ {sch_path}  (exists={os.path.exists(sch_path)})")

    # SPICE netlist
    spice_path = os.path.join(out_dir, "example_amp_sim.sp")
    export_spice(circ, spice_path)
    print(f"  ✓ {spice_path}")

    # 验证 .kicad_sch 中参数已写入
    import re
    with open(sch_path, encoding="utf-8") as f:
        sch_txt = f.read()
    print("\n---- .kicad_sch 中器件值验证 ----")
    for m in re.finditer(
        r'\(symbol\s*\(lib_id "Device:R"\)([\s\S]*?)\)\s*\)\s*(?:\(symbol|\Z)',
        sch_txt):
        block = m.group(0)
        prefix_m = re.search(r'\(property "SPICE_Prefix" "([^"]+)"', block)
        value_m = re.search(r'\(property "Value" "([^"]+)"', block)
        if prefix_m and value_m:
            print(f"  {prefix_m.group(1)}: Value={value_m.group(1)}")


def verify_final(r1_opt: float, rd_opt: float):
    """重新跑一次完整仿真验证最终原理图。"""
    print("\n" + "=" * 70)
    print("最终验证：基于优化后参数的完整仿真")
    print("=" * 70)
    res = simulate(r1=r1_opt, rd=rd_opt,
                   iter_id=_iter_counter["n"] + 3, log=True)
    print(f"\n  DC: Vgs={res['vgs']:.4f}V, Vds={res['vds']:.4f}V, "
          f"饱和区={'✓' if res['sat_ok'] else '✗'}")
    print(f"  AC: 增益@1kHz = {res['gain_1k']:.3f} V/V ({res['gain_db']:.2f} dB)")


def _load_optimal_from_json():
    """若 opt_result.json 已存在，读取最优参数，避免重跑优化。"""
    if not os.path.exists(RESULT_JSON):
        return None
    with open(RESULT_JSON) as f:
        data = json.load(f)
    opt = data.get("optimal")
    if not opt or "r1" not in opt or "rd" not in opt:
        return None
    return float(opt["r1"]), float(opt["rd"])


def main():
    # --regen-only：跳过优化，用 opt_result.json 中的最优参数重生原理图 + 验证
    regen_only = "--regen-only" in sys.argv

    if regen_only:
        opt = _load_optimal_from_json()
        if opt is None:
            print(f"✗ 找不到 {RESULT_JSON} 或其中无 optimal 字段")
            sys.exit(1)
        r1_opt, rd_opt = opt
        print("=" * 70)
        print(f"--regen-only：从 {RESULT_JSON} 读取最优参数")
        print(f"  R1 = {r1_opt/1e3:.3f} kΩ,  Rd = {rd_opt/1e3:.3f} kΩ")
        print("=" * 70)
    else:
        r1_opt, rd_opt, _ = run_optimization()

    regenerate_schematic(r1_opt, rd_opt)
    verify_final(r1_opt, rd_opt)

    # ===== 一键生成可视化报告（不改工具链，只做展示层） =====
    try:
        from tools.report import generate_report_from_opt_files
        out_html = os.path.join(OUT_DIR, "report.html")
        html_path = generate_report_from_opt_files(LOG_CSV, RESULT_JSON,
                                                   out_html=out_html)
        print(f"\n  ✓ 可视化报告已保存: {html_path}")
        if os.name == "nt":
            try:
                os.startfile(html_path)  # noqa: attr-defined
                print("     (已用默认浏览器打开)")
            except Exception:
                pass
    except Exception as e:
        print(f"\n  ⚠ 报告生成跳过: {type(e).__name__}: {e}")

    print("\n" + "=" * 70)
    print("完成 — 优化后的原理图、仿真与报告均已就绪")
    print("=" * 70)


if __name__ == "__main__":
    main()
