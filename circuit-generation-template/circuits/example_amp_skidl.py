"""【范例】BSS138W NMOS 共源放大器 —— SKiDL + KiCad 符号版（带 SPICE 模型字段）。

与 circuits/example_amp.py 拓扑完全一致，但用 KiCad symbol 库实例化器件，
每个器件在 .kicad_sch 中保存 SPICE 模型字段（fields），可被 EDA 工具识别。
额外提供 simulate() 评估函数，演示如何用 circuits.spice_utils 跑仿真。

新工程做法：
  1. 复制本文件 → circuits/your_circuit_skidl.py
  2. 改 build_example_amp_skidl → build_your_circuit_skidl（改器件/拓扑/模型）
  3. 改 simulate() 里的指标计算部分（vgs/vds/gain 等改成你的设计指标）
  4. import spice_utils 的通用函数不用改

⚠ SKiDL 关键约定（踩坑总结）：
  - set_default_tool(KICAD10) 必须在文件开头调用
  - MOSFET 实例名必须以 M 开头：fields["SPICE_Prefix"] = "M1"
    （SKiDL 默认给 Q1，会被 ngspice 当 BJT，报 "incorrect model type"）
  - generate_schematic(filepath=dir, top_name="basename")
    filepath 是目录，top_name 是文件名（无扩展名）
    不传 top_name 会用脚本名，生成错名文件！
  - .kicad_sch 中 property 顺序：Reference → Value → ... → SPICE_Prefix → SPICE_Value

运行：uv run python circuits/example_amp_skidl.py
"""
import os
import sys

# ⚠ 环境初始化必须在 import skidl 之前调用，否则 SKiDL 加载时读不到 symbol 路径，
#   还会在 cwd 写 .log/.erc（沙箱会拒）
_PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _PROJ_ROOT)
from tools._envinit import setup_env  # noqa: E402  (必须在 import skidl 之前)
setup_env()

from skidl import Part, Net, Circuit, set_default_tool, KICAD10

# ⭐ 复用通用工具库（新工程直接 import，不用改）
from circuits.spice_utils import (
    export_spice, run_ngspice, split_simulations,
    parse_rawfile, set_sim_log_path, append_log_row,
)

set_default_tool(KICAD10)


# BSS138W LEVEL=1 近似 SPICE 模型行（写在 fields["SPICE_Model"] 里）
BSS138W_MODEL_LINE = (
    ".model BSS138 NMOS ("
    "LEVEL=1 VTO=1.3 KP=0.04 LAMBDA=0.02 RS=1.0 RD=1.0 "
    "IS=1e-12 L=2e-6 W=100e-6)"
)


def build_example_amp_skidl(r1: float = 220e3, rd: float = 4.7e3) -> Circuit:
    """用 SKiDL + KiCad 符号构建 BSS138W 共源放大器，返回 SKiDL Circuit。

    每个 Part 的 fields 中写入 SPICE 模型字段，这些字段会出现在 .kicad_sch 和 .net 中。
    参数化：r1（栅极上分压）、rd（漏极电阻）可调，其余用默认值。
    """
    circ = Circuit(name="BSS138W_CS_Amp")

    # === 网络（节点名避开 Python 关键字：不用 in，用 vin） ===
    vdd = Net("VDD", circuit=circ)
    gnd = Net("GND", circuit=circ)
    gate = Net("gate", circuit=circ)
    drain = Net("drain", circuit=circ)
    src = Net("src", circuit=circ)
    vin = Net("vin", circuit=circ)
    out = Net("out", circuit=circ)

    # === 电源 ===
    v_dd = Part("Simulation_SPICE", "VDC", value="5V", circuit=circ)
    v_dd[1] += vdd
    v_dd[2] += gnd
    v_dd.fields["SPICE_Type"] = "VDC"
    v_dd.fields["SPICE_DC"] = "5"
    v_dd.fields["SPICE_Prefix"] = "Vdd"

    # === 栅极分压偏置 ===
    def _fmt_r(val: float) -> str:
        if val >= 1e6: return "%.3gM" % (val / 1e6)
        if val >= 1e3: return "%.3gk" % (val / 1e3)
        return "%.3g" % val

    r1_part = Part("Device", "R", value=_fmt_r(r1), circuit=circ)
    r1_part[1] += vdd
    r1_part[2] += gate
    r1_part.fields["SPICE_Prefix"] = "R1"
    r1_part.fields["SPICE_Value"] = "%.6g" % r1

    r2 = Part("Device", "R", value="100k", circuit=circ)
    r2[1] += gate
    r2[2] += gnd
    r2.fields["SPICE_Prefix"] = "R2"
    r2.fields["SPICE_Value"] = "100000"

    # === 漏极电阻 ===
    rd_part = Part("Device", "R", value=_fmt_r(rd), circuit=circ)
    rd_part[1] += vdd
    rd_part[2] += drain
    rd_part.fields["SPICE_Prefix"] = "Rd"
    rd_part.fields["SPICE_Value"] = "%.6g" % rd

    # === MOSFET BSS138 (pin1=G, pin2=S, pin3=D) ===
    m1 = Part("Transistor_FET", "BSS138", value="BSS138", circuit=circ)
    m1["D"] += drain
    m1["G"] += gate
    m1["S"] += src
    m1.fields["SPICE_Type"] = "MOS_N"
    # ⚠ SPICE 必须以 "M" 起头识别 MOSFET（Q=BJT，M=MOS）
    m1.fields["SPICE_Prefix"] = "M1"
    m1.fields["SPICE_PinMap"] = "D:3 G:1 S:2 B:S"
    m1.fields["SPICE_ModelName"] = "BSS138"
    m1.fields["SPICE_Model"] = BSS138W_MODEL_LINE

    # === 源极负反馈 + 旁路电容 ===
    rs = Part("Device", "R", value="1k", circuit=circ)
    rs[1] += src; rs[2] += gnd
    rs.fields["SPICE_Prefix"] = "Rs"

    cs = Part("Device", "C", value="10uF", circuit=circ)
    cs[1] += src; cs[2] += gnd
    cs.fields["SPICE_Prefix"] = "Cs"

    # === 输入耦合 + 信号源 ===
    cin = Part("Device", "C", value="1uF", circuit=circ)
    cin[1] += vin; cin[2] += gate
    cin.fields["SPICE_Prefix"] = "Cin"

    vsig = Part("Simulation_SPICE", "VSIN", value="AC 1", circuit=circ)
    vsig[1] += vin; vsig[2] += gnd
    vsig.fields["SPICE_Type"] = "VAC"
    vsig.fields["SPICE_DC"] = "0"
    vsig.fields["SPICE_AC"] = "1"
    vsig.fields["SPICE_Prefix"] = "Vsig"

    # === 输出耦合 + 负载 ===
    cout = Part("Device", "C", value="1uF", circuit=circ)
    cout[1] += drain; cout[2] += out
    cout.fields["SPICE_Prefix"] = "Cout"

    rl = Part("Device", "R", value="100k", circuit=circ)
    rl[1] += out; rl[2] += gnd
    rl.fields["SPICE_Prefix"] = "Rl"

    # === 电源符号（原理图参考，不参与 SPICE 仿真） ===
    gnd_sym = Part("power", "GND", circuit=circ)
    gnd_sym[1] += gnd
    gnd_sym.fields["SPICE_Skip"] = "1"

    return circ


# ====================================================================
# 仿真评估接口（供优化脚本调用 —— 新工程改这里的指标计算）
# ====================================================================
import tempfile
import numpy as np

_iter_counter = {"n": 0}


def simulate(r1: float, rd: float, *, iter_id: int | None = None,
             log: bool = True, work_dir: str | None = None) -> dict:
    """用给定 R1/Rd 构建电路 → 跑 DC+AC 仿真 → 返回结果字典。

    这是【范例】评估函数。新工程改写时：
      1. 参数列表改成你的设计参数（如 R, C, L, W 等）
      2. 调用 build_your_circuit_skidl(...) 替换 build_example_amp_skidl
      3. 指标计算部分（vgs/vds/sat_ok/gain_1k 等）改成你的设计指标
         例如：滤波器算 f_cutoff/ripple；稳压器算 vdrop/line_reg
      4. 日志打印格式按需调整
      5. CSV 表头字段在 set_sim_log_path() 调用处指定

    返回 dict 的 key 自定义，优化脚本的 objective() 会读这些 key 算目标值。
    """
    if work_dir is None:
        work_dir = tempfile.mkdtemp(prefix="circuit_sim_")

    # 1. 构建电路
    circ = build_example_amp_skidl(r1=r1, rd=rd)

    # 2. 导出 SPICE netlist（用 spice_utils 通用函数）
    spice_path = os.path.join(work_dir, "sim.sp")
    export_spice(circ, spice_path)
    op_path, ac_path = split_simulations(spice_path)

    # 3. 跑 DC + AC（用 spice_utils 通用函数）
    ret_op, _, _ = run_ngspice(op_path)
    ret_ac, _, _ = run_ngspice(ac_path)

    # 4. 解析结果
    result = {
        "r1": r1, "rd": rd, "iter": iter_id,
        "ret_op": ret_op, "ret_ac": ret_ac,
        "v_vdd": None, "v_gate": None, "v_drain": None,
        "v_src": None, "v_out": None,
        "vgs": None, "vds": None, "sat_ok": False,
        "gain_1k": 0.0, "gain_db": -1e9, "f_minus3db": None,
    }

    raw_dc = os.path.splitext(op_path)[0] + ".raw"
    raw_ac = os.path.splitext(ac_path)[0] + ".raw"

    # DC 工作点
    if ret_op == 0 and os.path.exists(raw_dc):
        res_dc, _ = parse_rawfile(raw_dc)
        if res_dc:
            by_low = {k.lower(): res_dc[k] for k in res_dc}
            for label, key in [("v_vdd", "v(vdd)"), ("v_gate", "v(gate)"),
                               ("v_drain", "v(drain)"), ("v_src", "v(src)"),
                               ("v_out", "v(out)")]:
                if key in by_low:
                    # ⚠ numpy 2.x：用 .item() 取标量，不能 float(1维数组)
                    result[label] = float(np.asarray(by_low[key]).ravel().real[0])
            if all(result[k] is not None for k in ("v_gate", "v_src", "v_drain")):
                result["vgs"] = result["v_gate"] - result["v_src"]
                result["vds"] = result["v_drain"] - result["v_src"]
                result["sat_ok"] = (result["vgs"] > 1.3
                                    and result["vds"] > (result["vgs"] - 1.3))

    # AC 频响
    if ret_ac == 0 and os.path.exists(raw_ac):
        res_a, _ = parse_rawfile(raw_ac)
        if res_a:
            by_low_a = {k.lower(): res_a[k] for k in res_a}
            if "frequency" in by_low_a and "v(out)" in by_low_a:
                freq = np.asarray(by_low_a["frequency"]).ravel().real
                vout = np.asarray(by_low_a["v(out)"]).ravel()
                mag = np.abs(vout)
                idx_1k = int(np.argmin(np.abs(freq - 1e3)))
                result["gain_1k"] = float(mag[idx_1k])
                result["gain_db"] = (20 * np.log10(result["gain_1k"])
                                     if result["gain_1k"] > 0 else -1e9)
                gain_max = float(mag.max())
                thr = gain_max / np.sqrt(2)
                below = np.where(mag < thr)[0]
                if len(below):
                    low_side = below[below < idx_1k] if idx_1k > 0 else below
                    edge_idx = int(low_side[-1] if len(low_side) else below[0])
                    result["f_minus3db"] = float(np.real(freq[edge_idx]))

    # 5. 日志打印（每次迭代一行，方便观察优化过程）
    if log:
        tag = f"[iter {iter_id:>3d}] " if iter_id is not None else ""
        sat_str = "✓" if result["sat_ok"] else "✗"
        vgs_str = f"{result['vgs']:6.3f}" if result['vgs'] is not None else "  N/A"
        vds_str = f"{result['vds']:6.3f}" if result['vds'] is not None else "  N/A"
        print(f"{tag}R1={r1/1e3:8.2f}k  Rd={rd/1e3:7.2f}k  | "
              f"Vgs={vgs_str}V Vds={vds_str}V [sat {sat_str}]  | "
              f"gain@1k={result['gain_1k']:8.3f} ({result['gain_db']:6.1f} dB)  "
              f"f-3dB={result['f_minus3db'] or 0:.1f}Hz")

    # 6. 写 CSV 日志（表头由 set_sim_log_path 设置）
    if iter_id is not None:
        append_log_row([
            iter_id, f"{r1:.6g}", f"{rd:.6g}",
            result["v_vdd"], result["v_gate"], result["v_drain"],
            result["v_src"], result["v_out"],
            result["vgs"], result["vds"], int(result["sat_ok"]),
            f"{result['gain_1k']:.6g}", f"{result['gain_db']:.6g}",
            f"{result['f_minus3db']:.6g}" if result["f_minus3db"] else "",
            ret_op, ret_ac,
        ])

    return result


def main():
    """完整流程：构建 → ERC → 导出 .net/.kicad_sch/.sp → 仿真。"""
    circ = build_example_amp_skidl()

    print("=" * 60)
    print("BSS138W CS Amp — SKiDL + KiCad 符号版")
    print("=" * 60)
    print(f"器件数: {len(circ.parts)}")
    for p in circ.parts:
        pins_str = ", ".join(f"{pin.num}:{pin.name}" for pin in p.pins)
        print(f"  {p.ref:6s} {p.name:20s} value={p.value or '':8s} pins=[{pins_str}]")

    # ERC
    print("\n--- ERC ---")
    try:
        circ.ERC()
        print("  ✓ ERC 通过")
    except Exception as e:
        print(f"  ✗ ERC: {e}")

    out_dir = os.path.dirname(os.path.abspath(__file__))

    # KiCad 网表
    print("\n--- 生成 KiCad 网表 ---")
    net_path = os.path.join(out_dir, "example_amp_kicad.net")
    circ.generate_netlist(file_=net_path)
    print(f"  ✓ {net_path}")

    # KiCad 原理图
    # ⚠ 必须传 top_name，否则文件名 = 调用脚本名（踩坑 #12）
    print("\n--- 生成 KiCad 原理图 ---")
    sch_name = "example_amp_skidl"
    sch_path = os.path.join(out_dir, sch_name + ".kicad_sch")
    if os.path.exists(sch_path):
        os.remove(sch_path)
    circ.generate_schematic(filepath=out_dir, top_name=sch_name)
    print(f"  ✓ {sch_path}")

    # SPICE netlist
    print("\n--- 导出 SPICE netlist ---")
    spice_path = os.path.join(out_dir, "example_amp_sim.sp")
    spice_txt = export_spice(circ, spice_path)
    print(f"  ✓ {spice_path}")
    print("  --- 内容预览 ---")
    for line in spice_txt.strip().splitlines()[:18]:
        print(f"  | {line}")

    # 仿真
    print("\n--- 仿真（用 spice_utils） ---")
    set_sim_log_path(None)  # 范例不写 CSV
    result = simulate(r1=220e3, rd=4.7e3, iter_id=1, log=True,
                      work_dir=os.path.join(out_dir, "_sim"))
    print(f"\n  DC: Vgs={result['vgs']:.4f}V, Vds={result['vds']:.4f}V, "
          f"饱和区={'✓' if result['sat_ok'] else '✗'}")
    print(f"  AC: 增益@1kHz = {result['gain_1k']:.3f} V/V "
          f"({result['gain_db']:.2f} dB)")


if __name__ == "__main__":
    main()
