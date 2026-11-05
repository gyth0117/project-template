"""【模板】子进程模式仿真脚本 —— DC 工作点 + AC 频响 + Bode 图。

电路用 PySPICE 原生 Circuit 描述，仿真走 circuits/spice_utils.py 的
ngspice_con 子进程链路（netlist → ngspice → ASCII rawfile 解析）。
不用 PySPICE 自带的 rawfile 解析器——它读不了 ngspice-46 的 ASCII rawfile
（报 "NameError: Cannot locate binary data"，见 README §8 踩坑 #7）。

新工程做法：
  1. 复制本文件 → simulations/sim_your_circuit.py
  2. 改 import：from circuits.example_amp import build_example_amp → 你的电路
  3. 改 DC_NODES / AC_OUT_NODE，以及 check_saturation() 里的工作区条件
  4. 改 AC_SPEC 扫描范围和 plot_ac() 的标题

⚠ 关键点：
  - Windows 必须用 ngspice_con.exe（控制台版），不能用 ngspice.exe
  - 输出被重定向到管道且控制台是 GBK 时，先设 PYTHONUTF8=1，
    否则 ✓/✗ 会报 UnicodeEncodeError

运行：uv run python simulations/sim_subprocess.py
"""
import os
import sys
import tempfile

import numpy as np
import matplotlib
matplotlib.use("Agg")  # 无显示环境也能保存图片
import matplotlib.pyplot as plt

# 允许 `python simulations/xxx.py` 直接运行
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from circuits.example_amp import build_example_amp
from circuits.spice_utils import (
    print_ac_response,
    print_dc_op,
    run_ngspice,
    split_simulations,
)

# 【电路专属】节点名与扫描配置 —— 新工程改这里
DC_NODES = ["vdd", "gate", "drain", "src", "out"]
AC_OUT_NODE = "out"
AC_SPEC = "dec 10 1 1e7"   # 10 点/十倍频，1Hz ~ 10MHz
VTH = 1.3                  # NMOS 阈值电压，用于饱和区判断


def write_netlist(circuit, path, ac_spec=AC_SPEC):
    """把 PySPICE Circuit 的 netlist 落盘，并补上 .op / .ac 控制卡。"""
    with open(path, "w") as f:
        f.write(str(circuit))
        f.write("\n.op\n.ac %s\n.end\n" % ac_spec)
    return path


def check_saturation(vals):
    """【电路专属】MOSFET 饱和区判断 —— 新工程换成你的器件工作区条件。"""
    if not all(k in vals for k in ("gate", "src", "drain")):
        print("  无法判断工作区（缺少 gate/src/drain 节点电压）")
        return None, None, None
    vgs = vals["gate"] - vals["src"]
    vds = vals["drain"] - vals["src"]
    sat = vgs > VTH and vds > (vgs - VTH)
    print(f"  Vgs = {vgs:.4f} V   (阈值 Vth ≈ {VTH} V)")
    print(f"  Vds = {vds:.4f} V")
    print(f"  饱和区: {'是 ✓' if sat else '否 ✗（需调偏置）'}")
    return vgs, vds, sat


def plot_ac(freq, mag, savepath):
    """保存 Bode 幅频图（对数坐标）。"""
    db = 20 * np.log10(np.maximum(mag, 1e-30))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.semilogx(freq, db)
    ax.set_xlabel("Frequency [Hz]")
    ax.set_ylabel("Gain [dB]")
    ax.set_title("AC Frequency Response")   # 【电路专属】改标题
    ax.grid(True, which="both", ls=":", alpha=0.5)
    gain_max_db = float(db.max())
    ax.axhline(gain_max_db - 3, color="r", ls="--", alpha=0.5, label="-3 dB")
    ax.legend()
    fig.tight_layout()
    fig.savefig(savepath, dpi=120)
    plt.close(fig)
    print(f"  Bode 图已保存：{savepath}")


def main():
    work_dir = tempfile.mkdtemp(prefix="sim_subprocess_")
    circuit = build_example_amp()

    # 步骤 1：导出 netlist（不依赖 ngspice，可先核对拓扑）
    spice_path = os.path.join(work_dir, "example_amp.sp")
    write_netlist(circuit, spice_path)
    print("=" * 60)
    print("SPICE Netlist（拓扑校验）")
    print("=" * 60)
    print(str(circuit))

    # 步骤 2：拆成 op/ac 两份再跑，避免 ngspice 多分析时 rawfile 互相覆盖
    print("\n" + "=" * 60)
    print("子进程模式仿真（ngspice_con + spice_utils 解析）")
    print("=" * 60)
    op_sp, ac_sp = split_simulations(spice_path)
    ret_op, _, err_op = run_ngspice(op_sp)
    ret_ac, _, err_ac = run_ngspice(ac_sp)

    if ret_op != 0:
        print(f"  [DC 仿真失败] ret={ret_op}\n{err_op}")
    else:
        print("\n" + "-" * 60)
        print("DC 工作点")
        print("-" * 60)
        vals = print_dc_op(os.path.splitext(op_sp)[0] + ".raw", DC_NODES)
        check_saturation(vals)

    if ret_ac != 0:
        print(f"  [AC 仿真失败] ret={ret_ac}\n{err_ac}")
        return

    print("\n" + "-" * 60)
    print("AC 频响")
    print("-" * 60)
    res = print_ac_response(os.path.splitext(ac_sp)[0] + ".raw", AC_OUT_NODE)
    if res:
        out_dir = os.path.dirname(os.path.abspath(__file__))
        plot_ac(res["freq"], res["mag"],
                os.path.join(out_dir, "ac_response.png"))


if __name__ == "__main__":
    main()
