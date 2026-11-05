"""【范例】BSS138W NMOS 共源放大器 —— PySPICE 原生 Circuit 版。

用作新电路的参考实现：用 PySpice.Spice.Netlist.Circuit 直接构建（不走 SKiDL）。
优点：代码短、仿真快、不依赖 KiCad symbol 库。
缺点：不能导出 .kicad_sch 原理图（那是 circuits/example_amp_skidl.py 的活）。

新工程做法：
  1. 复制本文件 → circuits/your_circuit.py
  2. 改函数名 build_example_amp → build_your_circuit
  3. 改拓扑/模型/参数
  4. 在 simulations/ 和 tools/ 里 import 使用

⚠ 关键 API 约定（踩坑总结）：
  - Circuit 类：from PySpice.Spice.Netlist import Circuit（接受 title）
    不要用 skidl.pyspice.Circuit（不接受 title，是 KiCad 网表导向）
  - model() 第二参数名是 modele_type（PySPICE 特有拼写，不是 type/model_type）
  - 节点名避开 Python 关键字：不用 in/out，用 vin/vout
  - AC 分析参数顺序：simulator.ac("dec", 10, 1, 1e7) → (variation, npts, start, stop)
  - numpy 2.x：float(analysis['x']) 报错，用 float(np.asarray(analysis['x']).item())

运行：uv run python circuits/example_amp.py
"""
from PySpice.Spice.Netlist import Circuit
from PySpice.Unit import u_V, u_Ohm, u_F


# BSS138W LEVEL=1 近似 SPICE 模型（Shichman-Hodges）
# 新工程换器件时改这里；若用厂商 PSpice 模型，改成 .include 或 .lib 引用
BSS138W_MODEL = dict(
    name="BSS138W",
    modele_type="NMOS",   # ⚠ PySPICE 拼写：modele_type，不是 type
    LEVEL=1,
    VTO=1.3,        # 阈值电压 V
    KP=0.04,        # 跨导参数 A/V²
    LAMBDA=0.02,    # 沟道长度调制 1/V
    RS=1.0, RD=1.0, # 源/漏极欧姆电阻 Ω
    IS=1e-12,       # 衬底结反向饱和电流 A
    L=2e-6, W=100e-6,  # 沟道尺寸 m
)


def build_example_amp(
    vdd: float = 5.0,
    r1: float = 220e3,    # 栅极上分压
    r2: float = 100e3,    # 栅极下分压
    rd: float = 4.7e3,    # 漏极电阻
    rs: float = 1.0e3,    # 源极负反馈电阻
    cs: float = 10e-6,    # 源极旁路电容
    cin: float = 1e-6,    # 输入耦合电容
    cout: float = 1e-6,   # 输出耦合电容
    rl: float = 100e3,    # 负载
) -> Circuit:
    """构建参数化的 BSS138W 共源放大器，返回 PySPICE Circuit。

    拓扑：
        VDD ──Rd── drain ──Cout── out ──Rl── GND
                   │
                  M(BSS138W)  D=drain G=gate S=src B=src
                   │
                  src ──Rs── GND
                   │
                  Cs (src→GND 旁路)
        VDD ──R1── gate ──R2── GND   (分压偏置)
        vin ──Vsig(AC)──GND ; vin ──Cin── gate
    """
    c = Circuit("BSS138W_CS_Amp")
    c.model(**BSS138W_MODEL)

    # 直流电源
    c.V("dd", "vdd", 0, vdd @ u_V)

    # 栅极分压偏置
    c.R("1", "vdd", "gate", r1 @ u_Ohm)
    c.R("2", "gate", 0, r2 @ u_Ohm)

    # 漏极电阻
    c.R("d", "vdd", "drain", rd @ u_Ohm)

    # MOSFET: name drain gate source body model
    c.M("1", "drain", "gate", "src", "src", model="BSS138W")

    # 源极负反馈 + 旁路电容
    c.R("s", "src", 0, rs @ u_Ohm)
    c.C("s", "src", 0, cs @ u_F)

    # 输入耦合 + AC 信号源（1V 激励，便于直接读增益）
    # ⚠ 节点名避开 Python 关键字（不用 in，用 vin）
    c.C("in", "vin", "gate", cin @ u_F)
    c.V("sig", "vin", 0, "DC 0 AC 1")

    # 输出耦合 + 负载
    c.C("out", "drain", "out", cout @ u_F)
    c.R("l", "out", 0, rl @ u_Ohm)

    return c


if __name__ == "__main__":
    # 打印 netlist（不依赖 ngspice，可立即验证拓扑）
    c = build_example_amp()
    print("=" * 60)
    print("SPICE Netlist（拓扑校验）")
    print("=" * 60)
    print(str(c))
