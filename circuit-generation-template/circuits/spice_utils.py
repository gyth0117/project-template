"""SPICE 仿真通用工具库 —— 与具体电路无关，新工程直接 import 复用。

提供从 SKiDL Circuit → SPICE netlist → ngspice 仿真 → 结果解析的完整流水线，
已内置 ngspice-46 + numpy 2.x + PySPICE 1.5 的所有兼容性 patch。

典型用法（新工程的仿真评估函数）：

    from circuits.spice_utils import (
        export_spice, run_ngspice, split_simulations,
        _parse_ascii_rawfile, set_sim_log_path,
    )
    import numpy as np

    def evaluate(r, c, iter_id=None):
        circ = build_my_circuit(r, c)
        export_spice(circ, "my.sp")
        op_sp, ac_sp = split_simulations("my.sp")
        run_ngspice(op_sp); run_ngspice(ac_sp)
        dc, _ = _parse_ascii_rawfile(op_sp.replace(".sp", ".raw"))
        ac, _ = _parse_ascii_rawfile(ac_sp.replace(".sp", ".raw"))
        # ... 计算你的设计指标（增益/截止频率/相位裕度等）
        return {...}

兼容性 patch 清单（已内置，无需手动处理）：
  1. ngspice-46 输出 ASCII rawfile（Values: 块），自写解析器兼容
  2. ngspice-46 额外噪音行（Note:/Command:/Using SPARSE）自动过滤
  3. numpy 2.x 移除 np.fromstring —— 本模块不依赖 PySPICE 原生 rawfile 解析
  4. numpy 2.x 不允许 float(1维数组) —— 调用方用 float(np.asarray(x).item())

环境要求：
  - ngspice_con.exe 在 PATH 或通过 NGSPICE_CON 常量指定路径
  - KICAD10_SYMBOL_DIR 环境变量已设（SKiDL 用）
"""
import os
import re
import subprocess
from collections import OrderedDict

# ngspice 控制台版可执行文件路径
# Windows 下必须用 ngspice_con.exe（控制台版，-b 批处理向 stdout 输出），
# 不能用 ngspice.exe（交互版，不向 stdout 输出，解析失败）
NGSPICE_CON = r"C:\Spice64\bin\ngspice_con.exe"


# ====================================================================
# SPICE netlist 导出（SKiDL Circuit → .sp 文件）
# ====================================================================

def _value_to_spice(val: str) -> str:
    """把直观 value（如 '10uF'、'4.7k'、'5V'）转成 SPICE 数字字符串。

    支持比例前缀：meg/M/mil/k/K/M/m/u/µ/n/p（注意 M=meg, m=milli，区分大小写）。
    """
    if val is None:
        return ""
    s = str(val).strip()
    # 去掉单位后缀（F、R、Ω、V、H、S 等），保留数值与比例前缀
    s2 = re.sub(r"[VvΩΩFfHhSsRr]\s*$", "", s)
    if re.match(r"^[-+]?\d*\.?\d+([eE][-+]?\d+)?$", s2):
        return s2
    prefix_map = OrderedDict([
        ("meg", "e6"), ("MEG", "e6"), ("Meg", "e6"),
        ("mil", "e-3"),
        ("k", "e3"), ("K", "e3"),
        ("M", "e-3"), ("m", "e-3"),
        ("u", "e-6"), ("U", "e-6"), ("µ", "e-6"),
        ("n", "e-9"), ("N", "e-9"),
        ("p", "e-12"), ("P", "e-12"),
    ])
    for pfx, exp in prefix_map.items():
        if s2.endswith(pfx):
            base = s2[: -len(pfx)]
            if re.match(r"^[-+]?\d*\.?\d+([eE][-+]?\d+)?$", base):
                return base + exp
    return s


def _net_spice(pin) -> str:
    """把 pin 连接的 net 名映射为 SPICE 节点。GND → 0（SPICE 规则）。"""
    net = pin.net
    if net is None:
        raise ValueError(f"Pin {pin.part.ref}/{pin.num} 未连接")
    name = net.name
    if name.upper() == "GND":
        return "0"
    return name


def export_spice(circ, out_path: str,
                 ac_spec: str = "dec 10 1 10meg",
                 extra_control: list | None = None) -> str:
    """从 SKiDL Circuit 导出 SPICE netlist（带 .op/.ac 控制）。

    参数：
        circ: SKiDL Circuit 对象（parts 里每个 Part 应有 SPICE_* 字段）
        out_path: 输出 .sp 文件路径
        ac_spec: AC 扫描规格，默认 "dec 10 1 10meg"（10 点/十倍频，1Hz~10MHz）
        extra_control: 额外控制语句列表，如 [".tran 1us 1ms"]（会追加到 .ac 之后）

    返回写入的字符串。

    SPICE 字段约定（每个 Part 的 fields）：
        SPICE_Prefix  : 实例名（R1/C1/M1/Vdd/...），R/C/M/V 开头对应 SPICE 器件类型
        SPICE_Value   : 纯数字数值（无单位），优先用这个
        SPICE_Type    : 非二端器件类型（VDC/VAC/MOS_N/BJT_NPN/DIODE...）
        SPICE_PinMap  : 多引脚器件的 Pin 名→KiCad pin 号映射（"D:3 G:1 S:2 B:S"）
        SPICE_ModelName : .model 名
        SPICE_Model   : 完整 .model 定义行
        SPICE_DC      : 电压源 DC 值
        SPICE_AC      : 电压源 AC 幅值
        SPICE_Skip    : "1" 表示跳过该器件（如电源符号）
    """
    lines = [".title %s" % circ.name,
             "* 自动生成：SKiDL Circuit → SPICE",
             "*"]
    model_lines = []

    for p in circ.parts:
        if p.fields.get("SPICE_Skip") == "1":
            lines.append("* [skip] %s %s" % (p.ref, p.name))
            continue

        spice_type = p.fields.get("SPICE_Type", "")
        instance_name = p.fields.get("SPICE_Prefix") or p.ref
        pname = p.name

        if pname == "R":
            nodes = [_net_spice(p[1]), _net_spice(p[2])]
            val = p.fields.get("SPICE_Value") or _value_to_spice(p.value)
            lines.append("%s %s %s" % (instance_name, " ".join(nodes), val))
        elif pname == "C":
            nodes = [_net_spice(p[1]), _net_spice(p[2])]
            val = p.fields.get("SPICE_Value") or _value_to_spice(p.value)
            lines.append("%s %s %s" % (instance_name, " ".join(nodes), val))
        elif pname == "L":
            nodes = [_net_spice(p[1]), _net_spice(p[2])]
            val = p.fields.get("SPICE_Value") or _value_to_spice(p.value)
            lines.append("%s %s %s" % (instance_name, " ".join(nodes), val))
        elif spice_type == "VDC" or (pname == "VDC"):
            nodes = [_net_spice(p[1]), _net_spice(p[2])]
            dc = p.fields.get("SPICE_DC") or _value_to_spice(p.value)
            lines.append("%s %s DC %s" % (instance_name, " ".join(nodes), dc))
        elif spice_type == "VAC" or (pname == "VSIN"):
            nodes = [_net_spice(p[1]), _net_spice(p[2])]
            dc = p.fields.get("SPICE_DC", "0")
            ac = p.fields.get("SPICE_AC", "1")
            lines.append("%s %s DC %s AC %s" % (instance_name, " ".join(nodes), dc, ac))
        elif spice_type == "MOS_N" or (pname == "BSS138"):
            pinmap = {}
            for pin in p.pins:
                pinmap[pin.name or pin.num] = _net_spice(pin)
            d = pinmap.get("D") or _net_spice(p["D"])
            g = pinmap.get("G") or _net_spice(p["G"])
            s = pinmap.get("S") or _net_spice(p["S"])
            b = s  # body=source（默认；若需独立 body 偏置，改 SPICE_PinMap）
            model = p.fields.get("SPICE_ModelName", p.value or "NMOS")
            lines.append("%s %s %s" % (instance_name, " ".join([d, g, s, b]), model))
            model_line = p.fields.get("SPICE_Model")
            if model_line and model_line not in model_lines:
                model_lines.append(model_line)
        else:
            # 未知器件类型：注释标记，方便用户自己加分支
            lines.append("* [unknown] %s %s value=%s — 请在 export_spice 加分支" %
                         (p.ref, p.name, p.value))

    lines.append("")
    lines.append("* ---- 模型定义 ----")
    lines.extend(model_lines)

    lines.append("")
    lines.append("* ---- 仿真控制 ----")
    lines.append(".op")
    lines.append(".ac %s" % ac_spec)
    if extra_control:
        lines.extend(extra_control)
    lines.append(".end")

    content = "\n".join(lines) + "\n"
    out_dir = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w") as f:
        f.write(content)
    return content


# ====================================================================
# ngspice 子进程调用
# ====================================================================

def run_ngspice(spice_path: str, timeout: int = 120) -> tuple[int, str, str]:
    """运行 ngspice_con.exe 仿真 spice 文件，返回 (retcode, stdout, stderr)。

    会同时生成同名 .raw 文件（ngspice 的 -r 参数）。
    """
    raw_path = os.path.splitext(spice_path)[0] + ".raw"
    result = subprocess.run(
        [NGSPICE_CON, "-b", "-r", raw_path, spice_path],
        capture_output=True, text=True, timeout=timeout,
    )
    return result.returncode, result.stdout, result.stderr


def split_simulations(spice_path: str) -> tuple[str, str]:
    """把含 .op/.ac 的 .sp 拆成两个独立文件，避免 ngspice 多分析时 rawfile 覆盖。

    返回 (op_sp_path, ac_sp_path)。
    若原文件含 .tran，也会被拆进 ac 文件（可按需修改）。
    """
    base = os.path.splitext(spice_path)[0]
    with open(spice_path) as f:
        content = f.read()
    # 剥掉 .end
    content_noend = re.sub(r"\s*\.end\s*$", "", content, flags=re.IGNORECASE)
    # 去掉所有 .op / .ac / .tran 行
    content_clean = (re.sub(r"^\s*\.(op|ac|tran)\b.*$", "", content_noend,
                            flags=re.MULTILINE | re.IGNORECASE).rstrip() + "\n")

    op_path = base + "_op.sp"
    with open(op_path, "w") as f:
        f.write(content_clean + ".op\n.end\n")

    ac_path = base + "_ac.sp"
    # 重新提取原 .ac 行（保留用户的扫描范围）
    ac_match = re.search(r"^\s*(\.ac\b.*)$", content_noend,
                         flags=re.MULTILINE | re.IGNORECASE)
    ac_line = ac_match.group(1) if ac_match else ".ac dec 10 1 10meg"
    with open(ac_path, "w") as f:
        f.write(content_clean + ac_line + "\n.end\n")
    return op_path, ac_path


# ====================================================================
# ngspice rawfile 解析（兼容 ngspice-46 ASCII 格式）
# ====================================================================

def parse_rawfile(raw_path: str):
    """解析 ngspice rawfile，返回 (dict {name: numpy_array}, error_msg)。

    兼容：
      - ASCII 格式（Values: 块，ngspice-46 默认）
      - DC Operating Point（Flags: real, No. Points: 1）
      - AC Sweep（Flags: complex，实+虚两列）
      - Transient（Flags: real，多点）

    变量名以 rawfile header 中的 "N name name" 行为准（如 v(gate)/v(drain)/frequency）。
    """
    import numpy as np
    with open(raw_path, "rb") as f:
        data = f.read()

    values_line = b"Values:"
    binary_line = b"Binary:"
    idx_v = data.find(values_line)
    idx_b = data.find(binary_line)

    # 优先 ASCII（ngspice-46 默认），其次 Binary（旧版或 Linux 版）
    if idx_v >= 0 and (idx_b < 0 or idx_b > idx_v):
        header = data[:idx_v].decode("utf-8", errors="replace")
        blob = data[idx_v + len(values_line):]
        nums = re.findall(rb"[-+]?(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?", blob)
        floats = [float(x) for x in nums]
    elif idx_b >= 0:
        # Binary 模式（备用，本环境一般用不到）
        header = data[:idx_b].decode("utf-8", errors="replace")
        # 注意：numpy 2.x 移除 np.fromstring 二进制模式，用 frombuffer
        # 此分支仅作占位，如需启用请参考 PySPICE 原生 RawFile 实现
        return None, "Binary rawfile 模式未实现，请用 ASCII（ngspice-46 默认）"
    else:
        return None, "rawfile 不含 Values/Binary 块（未知格式）"

    # 解析变量数/点数/标志
    m = re.search(r"No\. Variables:\s*(\d+)", header)
    if not m:
        return None, "无法确定 No. Variables"
    nvar = int(m.group(1))
    m = re.search(r"No\. Points:\s*(\d+)", header)
    if not m:
        return None, "无法确定 No. Points"
    npts = int(m.group(1))
    m = re.search(r"Flags:\s*(\w+)", header)
    flags = m.group(1) if m else "real"

    cols = (2 * nvar) if flags == "complex" else nvar
    expected = cols * npts
    if len(floats) < expected:
        return None, f"数值数 {len(floats)} < 期望 {expected}"
    arr = np.array(floats[:expected]).reshape((npts, cols)).T
    if flags == "complex":
        cplx = np.array(arr[0::2], dtype=np.complex128)
        cplx.imag = arr[1::2]
        arr = cplx

    # 变量名（tab 开头的行，如 "0 frequency frequency"）
    var_names = []
    for line in header.splitlines():
        parts = line.lstrip().split("\t")
        if len(parts) >= 3 and parts[0].strip().isdigit():
            try:
                idx = int(parts[0].strip())
                name = parts[1].strip()
            except Exception:
                continue
            if idx == len(var_names):
                var_names.append(name)

    result = {}
    for i, nm in enumerate(var_names):
        result[nm] = arr[i]
    return result, None


# 向后兼容别名（旧代码用 _parse_ascii_rawfile 名字）
_parse_ascii_rawfile = parse_rawfile


# ====================================================================
# 仿真日志（CSV，供优化脚本记录每次迭代）
# ====================================================================

_SIM_LOG_ROWS: list[dict] = []
_SIM_LOG_PATH: str | None = None


def set_sim_log_path(path: str | None, header_fields: list | None = None):
    """设置全局仿真日志 CSV 路径；设置后每次评估可手动追加一行。

    参数：
        path: CSV 文件路径；传 None 关闭日志
        header_fields: 自定义表头字段（默认用通用字段）
    """
    global _SIM_LOG_PATH
    _SIM_LOG_PATH = path
    if path and not os.path.exists(path):
        import csv as _csv
        if header_fields is None:
            header_fields = ["iter", "params", "v_nodes", "metrics",
                             "ret_op", "ret_ac"]
        with open(path, "w", newline="") as f:
            _csv.writer(f).writerow(header_fields)


def append_log_row(row: list):
    """向 _SIM_LOG_PATH 追加一行（需先 set_sim_log_path）。"""
    if not _SIM_LOG_PATH:
        return
    import csv as _csv
    with open(_SIM_LOG_PATH, "a", newline="") as f:
        _csv.writer(f).writerow(row)


# ====================================================================
# 通用结果打印（可按需改写）
# ====================================================================

def print_dc_op(raw_path_dc: str, node_names: list[str]):
    """打印 DC 工作点（指定节点名列表，如 ["vdd","gate","drain"]）。"""
    import numpy as np
    res, err = parse_rawfile(raw_path_dc)
    if err:
        print(f"  [DC 解析跳过] {err}")
        return {}
    print("--- DC 工作点 ---")
    by_low = {k.lower(): res[k] for k in res}
    vals = {}
    for n in node_names:
        key = "v(%s)" % n.lower()
        if key in by_low:
            vals[n] = float(np.asarray(by_low[key]).ravel().real[0])
            print(f"  V({n:8s}) = {vals[n]:.4f} V")
    return vals


def print_ac_response(raw_path_ac: str, out_node: str = "out",
                      ref_freq: float = 1e3):
    """打印 AC 频响：中频增益 @ref_freq + -3dB 边缘频率。"""
    import numpy as np
    res, err = parse_rawfile(raw_path_ac)
    if err:
        print(f"  [AC 解析跳过] {err}")
        return {}
    print("--- AC 频响 ---")
    by_low = {k.lower(): res[k] for k in res}
    if "frequency" not in by_low or "v(%s)" % out_node.lower() not in by_low:
        print(f"  缺少变量。可用: {list(by_low.keys())}")
        return {}
    freq = np.asarray(by_low["frequency"]).ravel().real
    vout = np.asarray(by_low["v(%s)" % out_node.lower()]).ravel()
    mag = np.abs(vout)
    idx_ref = int(np.argmin(np.abs(freq - ref_freq)))
    gain_ref = float(mag[idx_ref])
    print(f"  增益 |V({out_node})/Vin| @ {ref_freq:.0f}Hz = {gain_ref:.3f} V/V "
          f"({20 * np.log10(gain_ref):.1f} dB)")
    gain_max = float(mag.max())
    thr = gain_max / np.sqrt(2)
    below = np.where(mag < thr)[0]
    if len(below):
        low_side = below[below < idx_ref] if idx_ref > 0 else below
        edge_idx = int(low_side[-1] if len(low_side) else below[0])
        f_edge = float(np.real(freq[edge_idx]))
        print(f"  -3dB 边缘频率 ≈ {f_edge:.1f} Hz")
    return {"freq": freq, "mag": mag, "gain_ref": gain_ref}
