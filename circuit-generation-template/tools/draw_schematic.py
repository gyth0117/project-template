"""【范例】用 schemdraw 绘制电路原理图（不依赖 KiCad，纯 Python）。

适合做文档插图。新工程改 draw_example_amp() 里的器件和连接即可。

运行：uv run python tools/draw_schematic.py
"""
import os
import schemdraw
import schemdraw.elements as elm


def draw_example_amp(savepath: str):
    """用 schemdraw 绘制 BSS138W 共源放大器原理图并保存为 PNG。

    【电路专属】新工程改这里的拓扑。
    """
    d = schemdraw.Drawing(unit=2.5, fontsize=11)

    # 漏极支路：VDD → Rd → drain → M1 → src → Rs → GND
    d += elm.Vdd().label('VDD\n5V')
    d += elm.Resistor().down().label('Rd\n4.7kΩ')
    drain = elm.Dot()
    d += drain
    d += elm.Line().down().length(0.3)
    M = elm.NFet().anchor('drain').label('M1\nBSS138', loc='bottom')
    d += M
    d += elm.Line().down().at(M.source).length(0.3)
    src = elm.Dot().label('src', loc='right')
    d += src
    d += elm.Resistor().down().label('Rs\n1kΩ')
    d += elm.Ground()

    # Cs 旁路电容
    d += elm.Capacitor().right().at((src, 'center')).label('Cs\n10µF')
    d += elm.Line().down()
    d += elm.Ground()

    # 栅极支路
    d += elm.Line().left().at(M.gate).length(2)
    gate = elm.Dot().label('gate', loc='left')
    d += gate
    d += elm.Resistor().up().at((gate, 'center')).label('R1\n220kΩ')
    d += elm.Vdd().label('VDD')
    d += elm.Resistor().down().at((gate, 'center')).label('R2\n100kΩ')
    d += elm.Ground()

    # 输入支路
    d += elm.Capacitor().left().at((gate, 'center')).label('Cin\n1µF')
    d += elm.Dot().label('vin', loc='top')
    d += elm.SourceSin().down().label('Vsig\nAC 1V')
    d += elm.Ground()

    # 输出支路
    d += elm.Capacitor().right().at((drain, 'center')).label('Cout\n1µF')
    d += elm.Dot().label('out', loc='right')
    d += elm.Resistor().down().label('Rl\n100kΩ')
    d += elm.Ground()

    d.save(savepath, dpi=150)
    print(f"原理图已保存：{savepath}")


if __name__ == "__main__":
    out = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "circuits", "example_amp_schematic.png")
    draw_example_amp(out)
