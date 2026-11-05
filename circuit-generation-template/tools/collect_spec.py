"""电路设计需求采集器 —— 对话式引导，自然语言输入，结构化输出。

不用学任何格式，想到什么说什么，不确定的说"不确定"或"你建议"，
我会给参考值和建议。最后生成 spec.md（人读）+ spec.json（机读）。

用法：
    uv run python tools/collect_spec.py            # 交互式对话（推荐）
    uv run python tools/collect_spec.py --demo     # 演示模式（预设数据，不交互，看输出效果）
    uv run python tools/collect_spec.py --out my_spec  # 自定义输出文件名（无扩展名）

输出文件（默认在工程根目录）：
    spec.md    —— 人类可读的需求文档（自然语言描述 + 结构化摘要表）
    spec.json  —— 机器可读的结构化需求（给 optimize_template.py / report.py 用）

设计理念：
  - 不做表单，做对话。像一个懂电路的老工程师带你过需求。
  - 智能追问：你说"放大器"，它追问增益/带宽/阻抗；你说"滤波器"，它追问截止频率/阶数/纹波。
  - 容错：不确定的参数可以跳过或要建议，后续可以手动改 spec.md / spec.json。
  - 可扩展：新电路类型只需在 CIRCUIT_TEMPLATES 里加一个模板。
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ======================================================================
# 单位解析工具
# ======================================================================

# 工程常用单位前缀 → 乘数
_UNIT_PREFIXES = {
    "p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "m": 1e-3,
    "k": 1e3, "K": 1e3, "M": 1e6, "G": 1e9, "g": 1e9,
}


def parse_value(s):
    """解析带工程单位/后缀的数值字符串，返回 float。

    支持：
      "5k"      → 5000.0
      "4.7k"    → 4700.0
      "10mV"    → 0.01  (V 后缀被忽略，由调用方知道单位)
      "20kHz"   → 20000.0
      "46dB"    → 46.0  (dB 后缀被忽略)
      "100"     → 100.0
      "1e-6"    → 1e-6
      "±15V"    → 跳过 ±，取 15.0
    """
    if s is None:
        return None
    s = str(s).strip()
    if not s:
        return None
    # 去掉前导 ±（双电源标记，调用方处理正负）
    s = s.lstrip("±+- ")
    # 科学计数法直接 float
    try:
        return float(s)
    except ValueError:
        pass
    # 提取数字 + 可选前缀 + 可选单位后缀
    m = re.match(r"^([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*([pnuµmkKMgG]?).*", s)
    if m:
        num = float(m.group(1))
        prefix = m.group(2)
        if prefix and prefix in _UNIT_PREFIXES:
            num *= _UNIT_PREFIXES[prefix]
        return num
    return None


def parse_range(s):
    """解析频率/电压范围，返回 (low, high)。

    支持：
      "20Hz-20kHz"  → (20.0, 20000.0)
      "1k to 100k"  → (1000.0, 100000.0)
      "20~20000"    → (20.0, 20000.0)
    """
    if not s:
        return None
    parts = re.split(r"[-~到至]|to|TO|To", str(s).strip())
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) == 2:
        lo, hi = parse_value(parts[0]), parse_value(parts[1])
        if lo is not None and hi is not None:
            return (lo, hi)
    return None


# ======================================================================
# 交互式问答工具
# ======================================================================

def _input(prompt, default=None):
    """带默认值的 input，Ctrl+C/D 退出。"""
    try:
        hint = f"  [默认: {default}]" if default is not None else ""
        ans = input(f"{prompt}{hint}\n> ").strip()
        if not ans and default is not None:
            return str(default)
        return ans
    except (EOFError, KeyboardInterrupt):
        print("\n（已取消）")
        sys.exit(0)


def ask_text(prompt, default=None, hint=None):
    """自由文本问答。"""
    if hint:
        print(f"  💡 {hint}")
    return _input(prompt, default)


def ask_float(prompt, default=None, unit="", hint=None):
    """数值问答，解析工程单位。"""
    if hint:
        print(f"  💡 {hint}")
    while True:
        raw = _input(f"{prompt}" + (f" ({unit})" if unit else ""), default)
        if raw in ("不确定", "?", "你建议", "建议", "skip", "跳过", ""):
            return default
        val = parse_value(raw)
        if val is not None:
            return val
        print(f"  ⚠ 没看懂「{raw}」，试试数字带单位，比如 4.7k / 20kHz / 5V，或者说「你建议」")


def ask_range(prompt, default=None, hint=None):
    """范围问答（如带宽）。"""
    if hint:
        print(f"  💡 {hint}")
    while True:
        raw = _input(prompt, default)
        if raw in ("不确定", "?", "你建议", "建议", "skip", "跳过", ""):
            return default
        rng = parse_range(raw)
        if rng:
            return rng
        print(f"  ⚠ 没看懂「{raw}」，试试写成「20Hz-20kHz」或「1k to 100k」，或者说「你建议」")


def ask_choice(prompt, choices, default=None, hint=None):
    """选择题。choices 是 [(key, label)] 列表。"""
    if hint:
        print(f"  💡 {hint}")
    print(f"  选项：{', '.join(f'{k}={lbl}' for k, lbl in choices)}")
    while True:
        raw = _input(prompt, default).lower().strip()
        if raw in ("不确定", "?", "你建议", "建议", "skip", "跳过", ""):
            return default
        for k, lbl in choices:
            if raw == k or raw == lbl:
                return k
        print(f"  ⚠ 选一个：{', '.join(k for k, _ in choices)}")


# ======================================================================
# 电路类型模板 —— 每种类型有专属的追问项
# ======================================================================

CIRCUIT_TEMPLATES = {
    "amplifier": {
        "label": "放大器",
        "keywords": ["放大", "amplifier", "amp", "增益", "gain", "前置", "preamp",
                      "共源", "common source", "共射", "common emitter", "opamp"],
        "ask": "_ask_amplifier_specs",
    },
    "filter": {
        "label": "滤波器",
        "keywords": ["滤波", "filter", "低通", "lowpass", "高通", "highpass",
                      "带通", "bandpass", "带阻", "bandstop", "截止", "cutoff"],
        "ask": "_ask_filter_specs",
    },
    "oscillator": {
        "label": "振荡器",
        "keywords": ["振荡", "oscillator", "osc", "晶振", "crystal", "方波", "sine",
                      "正弦", "波形发生", "时钟", "clock"],
        "ask": "_ask_oscillator_specs",
    },
    "comparator": {
        "label": "比较器",
        "keywords": ["比较", "comparator", "阈值", "threshold", "施密特", "schmitt"],
        "ask": "_ask_comparator_specs",
    },
    "regulator": {
        "label": "稳压电源",
        "keywords": ["稳压", "regulator", "ldo", "电源", "power supply", "降压", "升压"],
        "ask": "_ask_regulator_specs",
    },
    "generic": {
        "label": "通用/其他",
        "keywords": [],
        "ask": "_ask_generic_specs",
    },
}


def detect_circuit_type(desc):
    """从自然语言描述中识别电路类型。"""
    desc_lower = desc.lower()
    scores = {}
    for ctype, tpl in CIRCUIT_TEMPLATES.items():
        if ctype == "generic":
            continue
        score = sum(1 for kw in tpl["keywords"] if kw.lower() in desc_lower)
        if score > 0:
            scores[ctype] = score
    if scores:
        return max(scores, key=scores.get)
    return "generic"


# ======================================================================
# 各电路类型的专属追问
# ======================================================================

def _ask_amplifier_specs(spec):
    """放大器专属追问。"""
    print("\n--- 放大器关键指标 ---")

    # 增益
    gain_raw = ask_text(
        "增益要多少？（可以说倍数如 200 倍，或 dB 如 46dB，或说输出要达到什么电平）",
        hint="例：200 倍 / 46dB / 输出 1Vrms / 你建议",
    )
    if gain_raw and gain_raw not in ("不确定", "?", "你建议", "建议", "skip", "跳过"):
        if "db" in gain_raw.lower():
            gain_db = parse_value(gain_raw)
            spec["performance"]["gain_min_dB"] = gain_db
            spec["performance"]["gain_min"] = 10 ** (gain_db / 20) if gain_db else None
        elif "v" in gain_raw.lower() or "输出" in gain_raw:
            spec["performance"]["gain_description"] = gain_raw
        else:
            gain = parse_value(gain_raw)
            spec["performance"]["gain_min"] = gain
            spec["performance"]["gain_min_dB"] = 20 * (gain ** 0.05) if gain else None  # 20*log10

    # 带宽
    bw = ask_range("带宽要求（-3dB 频率范围）",
                   default=(20, 20000),
                   hint="音频一般 20Hz-20kHz，RF 写中心频率+带宽")
    spec["performance"]["bandwidth_Hz"] = bw

    # 输入阻抗
    zin = ask_float("输入阻抗", default=10000, unit="Ω",
                    hint="高阻输入一般 10k-1M，匹配 50Ω 系统就写 50")
    spec["input"]["impedance_Ohm"] = zin

    # 输出阻抗
    zout = ask_float("输出阻抗（或负载阻抗）", default=10000, unit="Ω",
                     hint="驱动下一级一般 < 1k，驱动 50Ω 负载写 50")
    spec["output"]["load_impedance_Ohm"] = zout

    # 噪声
    noise = ask_choice("噪声要求", [
        ("low", "低噪声优先"), ("normal", "一般"), ("donot_care", "不关心"),
    ], default="normal", hint="低噪声设计会影响偏置电流和器件选择")
    spec["performance"]["noise_priority"] = noise

    # 失真
    thd = ask_float("失真要求 THD（百分比，可跳过）", default=None, unit="%",
                    hint="HiFi 一般 < 0.1%，可跳过")
    spec["performance"]["thd_max_percent"] = thd


def _ask_filter_specs(spec):
    """滤波器专属追问。"""
    print("\n--- 滤波器关键指标 ---")

    ftype = ask_choice("滤波器类型", [
        ("lowpass", "低通"), ("highpass", "高通"),
        ("bandpass", "带通"), ("bandstop", "带阻"),
    ], default="lowpass")
    spec["filter"]["type"] = ftype

    if ftype in ("lowpass", "highpass"):
        fc = ask_float("截止频率 fc", default=1000, unit="Hz",
                       hint="例：1kHz / 20kHz")
        spec["filter"]["cutoff_Hz"] = fc
    else:
        frange = ask_range("通带/阻带频率范围", default=(900, 1100),
                           hint="例：900Hz-1.1kHz")
        spec["filter"]["passband_Hz"] = frange

    order = ask_float("滤波器阶数", default=2,
                      hint="1阶=-20dB/dec，2阶=-40dB/dec，越高越陡但越复杂")
    spec["filter"]["order"] = int(order) if order else None

    ripple = ask_float("通带纹波（dB，可跳过）", default=None, unit="dB",
                       hint="巴特沃斯=0（最大平坦），切比雪夫>0")
    spec["filter"]["passband_ripple_dB"] = ripple

    stopband = ask_float("阻带衰减（dB，可跳过）", default=None, unit="dB",
                         hint="例：40dB")
    spec["filter"]["stopband_attenuation_dB"] = stopband


def _ask_oscillator_specs(spec):
    """振荡器专属追问。"""
    print("\n--- 振荡器关键指标 ---")

    freq = ask_float("振荡频率", default=1000, unit="Hz",
                     hint="例：1kHz / 16MHz / 433.92MHz")
    spec["oscillator"]["frequency_Hz"] = freq

    waveform = ask_choice("输出波形", [
        ("sine", "正弦"), ("square", "方波"), ("triangle", "三角"), ("sawtooth", "锯齿"),
    ], default="sine")
    spec["oscillator"]["waveform"] = waveform

    amp = ask_float("输出幅度（峰峰值 Vpp）", default=1.0, unit="V",
                    hint="例：1Vpp / 3.3Vpp")
    spec["oscillator"]["amplitude_Vpp"] = amp

    stab = ask_float("频率稳定度（ppm/°C，可跳过）", default=None, unit="ppm",
                     hint="晶振一般 10-50ppm，RC 振荡一般 >100ppm")
    spec["oscillator"]["stability_ppm_per_C"] = stab


def _ask_comparator_specs(spec):
    """比较器专属追问。"""
    print("\n--- 比较器关键指标 ---")

    thresh = ask_float("阈值电压", default=2.5, unit="V")
    spec["comparator"]["threshold_V"] = thresh

    hyst = ask_float("迟滞电压（可跳过，0=无迟滞）", default=0, unit="V",
                     hint="施密特触发器有迟滞，防噪声抖动")
    spec["comparator"]["hysteresis_V"] = hyst

    tresp = ask_float("响应时间（可跳过）", default=None, unit="ns",
                      hint="高速比较器一般 <100ns")
    spec["comparator"]["response_time_ns"] = tresp


def _ask_regulator_specs(spec):
    """稳压电源专属追问。"""
    print("\n--- 稳压电源关键指标 ---")

    vin = ask_range("输入电压范围", default=(7, 12),
                    hint="例：7V-12V（要稳到 5V 的话）")
    spec["regulator"]["vin_range_V"] = vin

    vout = ask_float("输出电压", default=5.0, unit="V")
    spec["regulator"]["vout_V"] = vout

    imax = ask_float("最大输出电流", default=0.5, unit="A",
                     hint="例：0.5A / 2A")
    spec["regulator"]["iout_max_A"] = imax

    ripple = ask_float("输出纹波（mVpp，可跳过）", default=None, unit="mV",
                       hint="LDO 一般 <10mVpp")
    spec["regulator"]["ripple_mVpp"] = ripple


def _ask_generic_specs(spec):
    """通用电路追问。"""
    print("\n--- 电路指标 ---")
    print("（通用模板，根据你的描述自由补充）")
    desc = ask_text("详细描述电路要实现的功能和关键指标",
                    hint="例：把 0-5V 的 PWM 信号转成 0-10V 模拟电压，带宽 1kHz，精度 8 位")
    spec["description"] = (spec.get("description", "") + " | " + desc).strip(" |")


# ======================================================================
# 通用约束追问（所有电路都要问）
# ======================================================================

def _ask_common_constraints(spec):
    """所有电路类型都要问的通用约束。"""
    print("\n--- 电源与器件约束 ---")

    # 电源
    vdd_raw = ask_text("电源电压", default="5V",
                       hint="例：5V / 3.3V / ±15V（双电源）/ 9V 电池")
    if vdd_raw:
        if "±" in vdd_raw or "-" in vdd_raw:
            vals = [parse_value(x) for x in re.split(r"[,/到至]", vdd_raw.replace("±", ""))]
            vals = [v for v in vals if v is not None]
            spec["power"]["vdd"] = vals[0] if vals else 5.0
            spec["power"]["single_supply"] = False
            spec["power"]["vdd_display"] = vdd_raw
        else:
            spec["power"]["vdd"] = parse_value(vdd_raw) or 5.0
            spec["power"]["single_supply"] = True
            spec["power"]["vdd_display"] = vdd_raw

    # 功耗
    imax = ask_float("静态电流上限（可跳过）", default=None, unit="mA",
                     hint="电池供电一般 <1mA，市电不限")
    spec["power"]["current_limit_mA"] = imax

    # 器件偏好
    print("\n--- 有源器件偏好 ---")
    dev = ask_text("用什么有源器件？（可跳过）",
                   default=None,
                   hint="例：BSS138 NMOS / 2N3904 BJT / NE5532 运放 / 不限定你建议")
    if dev and dev not in ("不确定", "?", "你建议", "建议", "skip", "跳过", ""):
        spec["devices"]["active"] = dev

    # 温度
    temp = ask_range("工作温度范围（可跳过）", default=(0, 50),
                     hint="商业级 0-70°C，工业级 -40-85°C")
    spec["constraints"]["temp_range_C"] = temp

    # 特殊要求
    print("\n--- 其他特殊要求 ---")
    special = ask_text("还有其他特殊要求吗？（噪声/失真/电源抑制/封装/成本...，可跳过）",
                       default=None,
                       hint="例：低噪声优先 / 必须贴片 / 成本 < 1 元")
    if special and special not in ("不确定", "?", "skip", "跳过", ""):
        spec["constraints"]["special"] = special


def _ask_optimization_goal(spec):
    """问优化目标。"""
    print("\n--- 优化目标 ---")
    print("（这决定了 optimize_template.py 自动调什么参数、最大化/最小化什么指标）")

    goals = [
        ("max_gain", "最大化增益"),
        ("max_bandwidth", "最大化带宽"),
        ("min_noise", "最小化噪声"),
        ("max_power_efficiency", "最大化能效（最小功耗）"),
        ("multi", "多目标平衡"),
        ("manual", "我自己后面手动指定"),
    ]
    goal = ask_choice("优化目标", goals, default="max_gain")
    spec["optimization"]["objective"] = goal

    if goal != "manual":
        params = ask_text("要优化哪些参数？（逗号分隔，可跳过用默认）",
                          default="R1, Rd",
                          hint="例：R1, Rd / R1, R2, Rc / C1, C2")
        if params and params not in ("不确定", "?", "skip", "跳过", ""):
            spec["optimization"]["params"] = [p.strip() for p in params.split(",")]


# ======================================================================
# 总结确认 + 输出
# ======================================================================

def _summarize(spec):
    """把 spec 格式化成人类可读的总结。"""
    lines = []
    lines.append(f"【电路类型】{CIRCUIT_TEMPLATES[spec['circuit_type']]['label']} —— {spec.get('description', '')}")
    p = spec.get("power", {})
    lines.append(f"【电源】{p.get('vdd_display', p.get('vdd', '?'))}"
                 + (f"，静态电流 ≤ {p['current_limit_mA']}mA" if p.get("current_limit_mA") else ""))

    inp = spec.get("input", {})
    if inp:
        parts = []
        if "impedance_Ohm" in inp:
            parts.append(f"输入阻抗 {inp['impedance_Ohm']}Ω")
        spec_in = spec.get("performance", spec.get("filter", spec.get("oscillator", {})))
        lines.append(f"【输入】{', '.join(parts)}" if parts else "")

    perf = spec.get("performance", {})
    if perf:
        parts = []
        if "gain_min_dB" in perf and perf["gain_min_dB"]:
            parts.append(f"增益 ≥ {perf['gain_min_dB']:.1f} dB")
        if "gain_min" in perf and perf["gain_min"]:
            parts.append(f"增益 ≥ {perf['gain_min']:.0f} 倍")
        if "bandwidth_Hz" in perf and perf["bandwidth_Hz"]:
            lo, hi = perf["bandwidth_Hz"]
            parts.append(f"带宽 {lo:.0f}-{hi:.0f} Hz")
        if "noise_priority" in perf:
            parts.append(f"噪声 {perf['noise_priority']}")
        if parts:
            lines.append(f"【性能】{', '.join(parts)}")

    dev = spec.get("devices", {})
    if dev.get("active"):
        lines.append(f"【器件】{dev['active']}")

    opt = spec.get("optimization", {})
    if opt.get("objective") and opt["objective"] != "manual":
        obj_label = dict([
            ("max_gain", "最大化增益"), ("max_bandwidth", "最大化带宽"),
            ("min_noise", "最小化噪声"), ("max_power_efficiency", "最大化能效"),
            ("multi", "多目标平衡"),
        ]).get(opt["objective"], opt["objective"])
        params = opt.get("params", [])
        lines.append(f"【优化目标】{obj_label}" + (f"，参数: {', '.join(params)}" if params else ""))

    cons = spec.get("constraints", {})
    if cons.get("temp_range_C"):
        lo, hi = cons["temp_range_C"]
        lines.append(f"【温度】{lo:.0f}-{hi:.0f}°C")
    if cons.get("special"):
        lines.append(f"【特殊】{cons['special']}")

    return "\n".join(lines)


def _new_empty_spec(ctype, description):
    """创建空的 spec 字典。"""
    return {
        "circuit_type": ctype,
        "description": description,
        "created": datetime.now().isoformat(timespec="seconds"),
        "power": {},
        "input": {},
        "output": {},
        "performance": {},
        "devices": {},
        "constraints": {},
        "optimization": {},
        # 各类型专属字段区（按需填充）
        "filter": {} if ctype == "filter" else {},
        "oscillator": {} if ctype == "oscillator" else {},
        "comparator": {} if ctype == "comparator" else {},
        "regulator": {} if ctype == "regulator" else {},
    }


def write_spec_json(spec, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)


def write_spec_md(spec, path):
    """生成人类可读的 spec.md（动态编号，不跳号）。"""
    sec_num = 0

    def next_section(title):
        nonlocal sec_num
        sec_num += 1
        header = f"## {sec_num}. {title}"
        if sec_num > 1:
            return "\n" + header  # join 时自动产生空行
        return header

    lines = [
        f"# 电路设计需求规格 —— {spec.get('description', spec['circuit_type'])}",
        "",
        f"> 生成时间：{spec.get('created', '')}",
        f"> 电路类型：{CIRCUIT_TEMPLATES[spec['circuit_type']]['label']}",
        "",
        next_section("功能描述"),
        "",
        spec.get("description", "（未填写）"),
        "",
    ]

    # 电源
    lines += [next_section("电源"), ""]
    p = spec.get("power", {})
    lines.append(f"- 电源电压: {p.get('vdd_display', p.get('vdd', '未指定'))}")
    if p.get("single_supply") is True:
        lines.append("- 供电方式: 单电源")
    elif p.get("single_supply") is False:
        lines.append("- 供电方式: 双电源")
    if p.get("current_limit_mA"):
        lines.append(f"- 静态电流上限: {p['current_limit_mA']} mA")

    # 输入
    inp = spec.get("input", {})
    if inp:
        lines += [next_section("输入信号"), ""]
        if inp.get("impedance_Ohm"):
            lines.append(f"- 输入阻抗: {inp['impedance_Ohm']} Ω")
        if inp.get("signal_amplitude_Vrms"):
            lines.append(f"- 信号幅度: {inp['signal_amplitude_Vrms']} Vrms")
        if inp.get("source_impedance_Ohm"):
            lines.append(f"- 源阻抗: {inp['source_impedance_Ohm']} Ω")

    # 输出
    out = spec.get("output", {})
    if out:
        lines += [next_section("输出"), ""]
        if out.get("load_impedance_Ohm"):
            lines.append(f"- 负载阻抗: {out['load_impedance_Ohm']} Ω")
        if out.get("target_amplitude_Vrms"):
            lines.append(f"- 目标输出幅度: {out['target_amplitude_Vrms']} Vrms")

    # 性能指标
    perf = spec.get("performance", {})
    if perf:
        lines += [next_section("性能指标"), ""]
        if perf.get("gain_min_dB"):
            lines.append(f"- 最小增益: {perf['gain_min_dB']:.1f} dB")
        if perf.get("gain_min"):
            lines.append(f"- 最小增益: {perf['gain_min']:.0f} 倍")
        if perf.get("gain_description"):
            lines.append(f"- 增益说明: {perf['gain_description']}")
        if perf.get("bandwidth_Hz"):
            lo, hi = perf["bandwidth_Hz"]
            lines.append(f"- 带宽 (-3dB): {lo:.0f} Hz – {hi:.0f} Hz")
        if perf.get("noise_priority"):
            noise_labels = {"low": "低噪声优先", "normal": "一般", "donot_care": "不关心"}
            lines.append(f"- 噪声要求: {noise_labels.get(perf['noise_priority'], perf['noise_priority'])}")
        if perf.get("thd_max_percent"):
            lines.append(f"- 最大失真 THD: {perf['thd_max_percent']}%")

    # 类型专属指标
    section_titles = {
        "filter": "滤波器参数", "oscillator": "振荡器参数",
        "comparator": "比较器参数", "regulator": "稳压电源参数",
    }
    for section_name, title in section_titles.items():
        section = spec.get(section_name, {})
        if section:
            lines += [next_section(title), ""]
            for k, v in section.items():
                lines.append(f"- {k}: {v}")

    # 器件
    dev = spec.get("devices", {})
    if dev:
        lines += [next_section("器件"), ""]
        if dev.get("active"):
            lines.append(f"- 有源器件: {dev['active']}")

    # 环境约束
    cons = spec.get("constraints", {})
    if cons:
        lines += [next_section("环境约束"), ""]
        if cons.get("temp_range_C"):
            lo, hi = cons["temp_range_C"]
            lines.append(f"- 工作温度: {lo:.0f}°C – {hi:.0f}°C")
        if cons.get("special"):
            lines.append(f"- 特殊要求: {cons['special']}")

    # 优化目标
    opt = spec.get("optimization", {})
    if opt:
        lines += [next_section("优化目标"), ""]
        obj_labels = {
            "max_gain": "最大化增益", "max_bandwidth": "最大化带宽",
            "min_noise": "最小化噪声", "max_power_efficiency": "最大化能效",
            "multi": "多目标平衡", "manual": "手动指定",
        }
        if opt.get("objective"):
            lines.append(f"- 目标: {obj_labels.get(opt['objective'], opt['objective'])}")
        if opt.get("params"):
            lines.append(f"- 优化参数: {', '.join(opt['params'])}")

    lines += ["", "---", "",
              "> 本文件由 `tools/collect_spec.py` 自动生成，可手动编辑修正。",
              "> 对应的结构化数据见 `spec.json`。", ""]

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ======================================================================
# 演示模式预设数据
# ======================================================================

def _demo_spec():
    """演示模式：音频前置放大器的完整 spec。"""
    return {
        "circuit_type": "amplifier",
        "description": "音频前置放大器：把驻极体麦克风的信号放大到线路电平",
        "created": datetime.now().isoformat(timespec="seconds"),
        "power": {
            "vdd": 5.0, "single_supply": True, "vdd_display": "5V",
            "current_limit_mA": 10.0,
        },
        "input": {
            "impedance_Ohm": 600.0,
            "signal_amplitude_Vrms": 0.005,
            "source_impedance_Ohm": 600.0,
        },
        "output": {
            "load_impedance_Ohm": 10000.0,
            "target_amplitude_Vrms": 1.0,
        },
        "performance": {
            "gain_min": 200.0,
            "gain_min_dB": 46.0,
            "bandwidth_Hz": [20.0, 20000.0],
            "noise_priority": "low",
            "thd_max_percent": 0.1,
        },
        "devices": {"active": "BSS138 NMOS（分立）"},
        "constraints": {
            "temp_range_C": [0.0, 50.0],
            "special": "低噪声优先，必须贴片封装",
        },
        "optimization": {
            "objective": "max_gain",
            "params": ["R1", "Rd"],
            "constraints": ["saturation_region"],
        },
    }


# ======================================================================
# 主流程
# ======================================================================

def run_interactive():
    """交互式对话采集需求。"""
    print("=" * 60)
    print("  电路设计需求采集器")
    print("  想到什么说什么，不确定就说「你建议」或「不确定」")
    print("=" * 60)

    # [1] 大方向
    print("\n[1/4] 先说大方向：你想设计什么电路？")
    desc = ask_text("  （自由描述，比如：做一个音频前置放大器，把麦克风信号放大到线路电平）",
                    hint="越具体越好，我会根据关键词判断电路类型并追问相关指标")
    ctype = detect_circuit_type(desc)
    print(f"\n  → 我判断这是【{CIRCUIT_TEMPLATES[ctype]['label']}】类电路")
    confirm = ask_choice("  对吗？", [("yes", "对"), ("no", "不对，我重选")], default="yes")
    if confirm == "no":
        ctype = ask_choice("  那选哪种？",
                           [(k, v["label"]) for k, v in CIRCUIT_TEMPLATES.items()],
                           default="generic")

    spec = _new_empty_spec(ctype, desc)

    # [2] 类型专属指标
    print(f"\n[2/4] {CIRCUIT_TEMPLATES[ctype]['label']} 专属指标")
    ask_fn = globals()[CIRCUIT_TEMPLATES[ctype]["ask"]]
    ask_fn(spec)

    # [3] 通用约束
    print(f"\n[3/4] 电源与约束")
    _ask_common_constraints(spec)

    # [4] 优化目标
    print(f"\n[4/4] 优化目标")
    _ask_optimization_goal(spec)

    # 总结确认
    print("\n" + "=" * 60)
    print("  整理好了，你看对不对：")
    print("=" * 60)
    print(_summarize(spec))
    print("=" * 60)

    confirm = ask_choice("\n确认吗？", [("yes", "确认，生成 spec"), ("edit", "我要改")], default="yes")
    if confirm == "edit":
        print("  （你可以直接跑完生成 spec.md 后手动编辑修正）")

    return spec


def main():
    ap = argparse.ArgumentParser(description="电路设计需求采集器（对话式）")
    ap.add_argument("--demo", action="store_true", help="演示模式（预设数据，不交互）")
    ap.add_argument("--out", default="spec", help="输出文件名（无扩展名，默认 spec）")
    args = ap.parse_args()

    if args.demo:
        spec = _demo_spec()
        print("【演示模式】使用预设数据（音频前置放大器）生成 spec：\n")
        print(_summarize(spec))
    else:
        spec = run_interactive()

    # 输出
    out_base = args.out
    if not os.path.isabs(out_base):
        out_base = os.path.join(PROJ_ROOT, out_base)

    md_path = out_base + ".md"
    json_path = out_base + ".json"

    write_spec_md(spec, md_path)
    write_spec_json(spec, json_path)

    print(f"\n{'=' * 60}")
    print(f"✓ spec.md   已生成: {md_path}")
    print(f"✓ spec.json 已生成: {json_path}")
    print(f"{'=' * 60}")
    print("\n后续工具链用法：")
    print("  - circuits/your_circuit_skidl.py 的 simulate() 读 spec.json 知道算哪些指标")
    print("  - tools/optimize_template.py 读 spec.json 的 optimization 字段设优化目标")
    print("  - tools/report.py 读 spec.json 展示需求 vs 实际对比")
    print("  - 手动修正：直接编辑 spec.md / spec.json 后重跑")


if __name__ == "__main__":
    main()
