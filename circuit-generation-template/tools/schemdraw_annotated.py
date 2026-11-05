"""【带标注的原理图】schemdraw 绘制 BSS138W CS 放大器，直接把元件值、DC 节点电压、
Vgs/Vds 标在图旁边，一张图就能看到"电路现在长成什么样"。

新工程做法：
  - 如果你的电路拓扑变了，改 draw_example_amp_annotated() 里的器件和连接
  - 元件值和节点电压作为参数传入，不用重新写绘图代码

输出：SVG（矢量，HTML 里可内嵌）+ PNG（高清）

运行：uv run python tools/schemdraw_annotated.py --r1 212974 --rd 15000 --v-gate 1.5976 --v-drain 0.7906 --v-src 0.2806 --vdd 5
"""
import argparse
import os
import sys
import textwrap

import schemdraw
import schemdraw.elements as elm


def draw_cs_amp_annotated(
    r1: float, rd: float,
    *,
    r2: float = 100e3, rs: float = 1e3, rl: float = 100e3,
    cs: float = 10e-6, cin: float = 1e-6, cout: float = 1e-6,
    vdd: float = 5.0,
    v_gate: float | None = None,
    v_drain: float | None = None,
    v_src: float | None = None,
    vgs: float | None = None,
    vds: float | None = None,
    sat_ok: bool | None = None,
    gain_1k: float | None = None,
    title: str | None = None,
    dpi: int = 150,
) -> tuple[str, str]:
    """绘制带参数/电压/指标标注的共源放大器原理图，返回 (svg_path, png_path)。

    参数：
        r1, rd          : 可调参数（Ω），一般是优化变量
        r2, rs, rl, ... : 其余元件值，用默认
        vdd             : 电源电压 V
        v_gate/v_drain/v_src: DC 节点电压 V，None 则不标注
        vgs/vds/sat_ok  : MOSFET 工作区判断，None 则不标注
        gain_1k         : @1kHz 中频增益 V/V，None 则不标注
        title           : 图标题（顶部大字）
        dpi             : PNG 分辨率
    返回 (svg_path, png_path)
    """
    # 单位格式化（Ω/F 自动换前缀，用于图上文字）
    def _ohm(v: float) -> str:
        if v >= 1e6: return f"{v/1e6:.3g} MΩ"
        if v >= 1e3: return f"{v/1e3:.3g} kΩ"
        if v >= 1:   return f"{v:.3g} Ω"
        return f"{v*1e3:.3g} mΩ"

    def _farad(v: float) -> str:
        if v >= 1e-6: return f"{v*1e6:.3g} µF"
        if v >= 1e-9: return f"{v*1e9:.3g} nF"
        return f"{v*1e12:.3g} pF"

    def _volt(v: float | None) -> str:
        return f"{v:.3f} V" if v is not None else "–"

    d = schemdraw.Drawing(unit=2.5, fontsize=11, inches_per_unit=0.45)

    # ======== 顶部标题 / 指标 ========
    top_lines = []
    if title:
        top_lines.append(title)
    if gain_1k is not None:
        import numpy as np
        db = 20 * np.log10(gain_1k) if gain_1k > 0 else -1e9
        top_lines.append(f"Gain @ 1kHz = {gain_1k:.1f} V/V  ({db:.1f} dB)")
    if top_lines:
        d += elm.Tag().label("\n".join(top_lines), fontsize=13)
        d += elm.Line().up().length(0.1)

    # ======== 漏极支路：VDD → Rd → drain → M1 → src → Rs → GND ========
    d += elm.Vdd().label(f"VDD\n{vdd:.0f} V")
    rd_elm = elm.Resistor().down().label(f"Rd\n{_ohm(rd)}")
    d += rd_elm

    if v_drain is not None:
        d += elm.Tag().at(rd_elm.end, dx=1.2, dy=0
                          ).label(f"V(drain)={_volt(v_drain)}", color="navy", fontsize=10)
    drain_dot = elm.Dot()
    d += drain_dot

    d += elm.Line().down().length(0.3)
    M = elm.NFet().anchor('drain').label('M1\nBSS138', loc='bottom')
    d += M

    # MOSFET 工作区标注
    if vgs is not None or vds is not None:
        mos_notes = []
        if vgs is not None: mos_notes.append(f"Vgs={vgs:.3f} V")
        if vds is not None: mos_notes.append(f"Vds={vds:.3f} V")
        if sat_ok is not None:
            mos_notes.append("Sat " + ("✓" if sat_ok else "✗"))
        d += elm.Tag().at(M.source, dx=1.6, dy=0.4
                          ).label("\n".join(mos_notes), color="maroon", fontsize=10)

    d += elm.Line().down().at(M.source).length(0.3)
    src_dot = elm.Dot()
    d += src_dot
    if v_src is not None:
        d += elm.Tag().at(src_dot.center, dx=-1.6, dy=0
                          ).label(f"V(src)={_volt(v_src)}", color="navy", fontsize=10)

    rs_elm = elm.Resistor().down().label(f"Rs\n{_ohm(rs)}")
    d += rs_elm
    d += elm.Ground()

    # Cs 旁路电容
    cs_elm = elm.Capacitor().right().at((src_dot.center[0], src_dot.center[1])
                                          ).label(f"Cs\n{_farad(cs)}")
    d += cs_elm
    d += elm.Line().down().length(1.0)
    d += elm.Ground()

    # ======== 栅极支路 ========
    d += elm.Line().left().at(M.gate).length(2)
    gate_dot = elm.Dot()
    d += gate_dot
    if v_gate is not None:
        d += elm.Tag().at(gate_dot.center, dx=-1.8, dy=0.4
                          ).label(f"V(gate)={_volt(v_gate)}", color="navy", fontsize=10)

    # R1（栅极上分压）
    r1_elm = elm.Resistor().up().at((gate_dot.center[0], gate_dot.center[1])
                                     ).label(f"R1\n{_ohm(r1)}")
    d += r1_elm
    d += elm.Vdd().label("VDD")

    # R2（栅极下分压）
    r2_elm = elm.Resistor().down().at((gate_dot.center[0], gate_dot.center[1])
                                       ).label(f"R2\n{_ohm(r2)}", loc="bottom")
    d += r2_elm
    d += elm.Ground()

    # ======== 输入支路 ========
    cin_elm = elm.Capacitor().left().at((gate_dot.center[0], gate_dot.center[1])
                                          ).label(f"Cin\n{_farad(cin)}")
    d += cin_elm
    d += elm.Dot().label("vin", loc="top")
    d += elm.SourceSin().down().label("Vsig\nAC 1 V")
    d += elm.Ground()

    # ======== 输出支路 ========
    cout_elm = elm.Capacitor().right().at((drain_dot.center[0], drain_dot.center[1])
                                            ).label(f"Cout\n{_farad(cout)}")
    d += cout_elm
    out_dot = elm.Dot().label("out", loc="top")
    d += out_dot
    rl_elm = elm.Resistor().down().label(f"Rl\n{_ohm(rl)}")
    d += rl_elm
    d += elm.Ground()

    # ======== 保存 ========
    out_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "simulations")
    os.makedirs(out_dir, exist_ok=True)

    base = "cs_amp_annotated"
    svg_path = os.path.join(out_dir, base + ".svg")
    png_path = os.path.join(out_dir, base + ".png")
    d.save(svg_path)
    d.save(png_path, dpi=dpi)
    return svg_path, png_path


def _main_cli():
    """命令行入口：python tools/schemdraw_annotated.py --r1 220000 --rd 4700 ..."""
    ap = argparse.ArgumentParser(description="绘制带参数/电压标注的 schemdraw 原理图")
    ap.add_argument("--r1", type=float, default=220e3)
    ap.add_argument("--rd", type=float, default=4.7e3)
    ap.add_argument("--r2", type=float, default=100e3)
    ap.add_argument("--rs", type=float, default=1e3)
    ap.add_argument("--rl", type=float, default=100e3)
    ap.add_argument("--cs", type=float, default=10e-6)
    ap.add_argument("--cin", type=float, default=1e-6)
    ap.add_argument("--cout", type=float, default=1e-6)
    ap.add_argument("--vdd", type=float, default=5.0)
    ap.add_argument("--v-gate", type=float, default=None)
    ap.add_argument("--v-drain", type=float, default=None)
    ap.add_argument("--v-src", type=float, default=None)
    ap.add_argument("--vgs", type=float, default=None)
    ap.add_argument("--vds", type=float, default=None)
    ap.add_argument("--sat", choices=["1", "0"], default=None)
    ap.add_argument("--gain-1k", type=float, default=None)
    ap.add_argument("--title", type=str, default=None)
    args = ap.parse_args()

    sat_ok = {"1": True, "0": False, None: None}[args.sat]
    svg, png = draw_cs_amp_annotated(
        r1=args.r1, rd=args.rd,
        r2=args.r2, rs=args.rs, rl=args.rl,
        cs=args.cs, cin=args.cin, cout=args.cout,
        vdd=args.vdd,
        v_gate=args.v_gate, v_drain=args.v_drain, v_src=args.v_src,
        vgs=args.vgs, vds=args.vds, sat_ok=sat_ok,
        gain_1k=args.gain_1k,
        title=args.title,
    )
    print("SVG:", svg)
    print("PNG:", png)


if __name__ == "__main__":
    _main_cli()
