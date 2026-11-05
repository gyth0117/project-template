# Circuit Project Template

> **SKiDL + PySPICE + ngspice + KiCad + scipy** 电路自动生成、仿真与参数优化工具链模板。
>
> 这个 template 封装了从环境部署到参数优化的全部可复用代码，新工程拷贝后只需改
> **电路拓扑**和**设计指标**两处，其余基础设施直接复用。

---

## 1. 前置环境（这台电脑已配好，换新电脑才需要做）

以下软件和环境变量**只需配置一次**，所有电路工程共用：

| 组件 | 路径 / 环境变量 | 说明 |
|---|---|---|
| Python 3.12 | 由 uv 自动下载管理 | **不用系统 3.14**（PySPICE/SKiDL 兼容性不足） |
| uv | `C:\Users\<你>\.local\bin\uv.exe` | Python 包/版本管理器 |
| ngspice-46 | `C:\Spice64\bin\ngspice_con.exe` | **必须用 `_con` 控制台版**，`ngspice.exe` 不行 |
| KiCad 10 | `C:\Program Files\KiCad\10.0\` | 提供 symbol 库 |
| `PATH` | 追加 `C:\Spice64\bin` 和 `C:\Program Files\KiCad\10.0\bin` | 让 ngspice_con 可被找到 |
| `KICAD10_SYMBOL_DIR` | `C:\Program Files\KiCad\10.0\share\kicad\symbols` | SKiDL 2.3.0 检测此变量 |
| `NGSPICE_LIBRARY_PATH` | `C:\Spice64\bin\libngspice-0.dll` | 共享库模式用（子进程模式不需要，DLL 缺失也不影响） |

**验证环境**（在任意目录）：
```powershell
ngspice_con --version                          # 有版本输出
Get-ChildItem $env:KICAD10_SYMBOL_DIR -Filter *.kicad_sym | Measure-Object  # 200+ 个
```

> 换新电脑时按本节重新安装上述软件并配置环境变量即可。本模板由
> `D:\01_lixuan\01_AI\01_CircuitGeneration` 的 TRAE 工程迁移而来，源工程目录中另有
> `piezo_chargepump`（真实落地案例，含 spec.md/spec.json 与优化结果）可作参考。
>
> ⚠ 脚本里有 `✓/✗` 等多字节符号。若输出被重定向到管道（TRAE/Codex 等捕获输出、
> 或 `python xxx.py > out.txt`）且控制台是 GBK，会报 `UnicodeEncodeError`。
> 先设 `$env:PYTHONUTF8="1"` 再运行即可。

---

## 2. Template 结构

```
circuit-generation-template/
├── README.md                          # 本文档（工程细节全在这里）
├── AGENTS.md                          # ⭐ Codex 入口：硬性规则 + 指回 README
├── pyproject.toml                     # 依赖清单（uv 管理）
├── .trae/
│   └── skills/
│       └── circuit-research-first/
│           └── SKILL.md               # ⭐⭐ 先调研后设计工作流（TRAE skill，随工程拷贝生效）
│
├── circuits/                          # 电路定义
│   ├── __init__.py
│   ├── spice_utils.py                 # ⭐ 通用工具库（不改，直接 import）
│   ├── example_amp.py                 # 范例：PySPICE 原生版（快速 prototyping）
│   └── example_amp_skidl.py           # 范例：SKiDL+KiCad 版（带 EDA 联动 + simulate()）
│
├── simulations/                       # 仿真脚本
│   ├── __init__.py
│   └── sim_subprocess.py              # 模板：PySPICE 建网表 + spice_utils 跑 ngspice，出 DC/AC/Bode
│
├── tools/                             # 工具脚本
│   ├── __init__.py
│   ├── _envinit.py                    # ⚠ 环境初始化（所有脚本最先 import，别直接跑）
│   ├── collect_spec.py                # ⭐⭐【需求采集】对话式引导，自然语言→spec.md/json
│   ├── check_env.py                   # 环境自检（不改，直接跑）
│   ├── test_skidl_kicad.py            # KiCad 联动测试（不改，直接跑）
│   ├── draw_schematic.py              # schemdraw 原理图绘制（改器件即可）
│   ├── schemdraw_annotated.py         # ⭐ 带节点电压/工作区标注的原理图 SVG/PNG
│   ├── report.py                      # ⭐⭐ 单文件 HTML 报告（原理图+Bode+收敛+日志）
│   ├── run_iteration_report.py        # ⭐⭐【最重要：交互调参可视化】单步试参立即出报告
│   ├── diag_ngspice.py                # ngspice 诊断（不改，报错时跑）
│   ├── diag_server.py                 # PySPICE Server 拦截诊断（不改，报错时跑）
│   └── optimize_template.py           # ⭐ scipy 参数优化模板（跑完成自动开 HTML 报告）
│
└── examples/                          # 杂项示例
    └── __init__.py
```

### 文件分类（哪些改、哪些不改）

| 文件 | 改不改 | 改什么 |
|---|---|---|
| `circuits/spice_utils.py` | **不改** | 通用工具：netlist 导出、ngspice 调用、rawfile 解析、CSV 日志 |
| `tools/_envinit.py` | **不改** | 环境初始化 + SKiDL 日志改到 %TEMP%（sandbox 写权限 bug 已 patch） |
| `tools/collect_spec.py` | **不改** | 需求采集器，对话式交互（新增电路类型时在 `CIRCUIT_TEMPLATES` 里加模板） |
| `tools/report.py` | **基本不改** | 改 report header 配色、加入你电路专属的指标卡片（可选） |
| `tools/schemdraw_annotated.py` | **改**（新拓扑时） | 换成你自己的电路画法 + 节点电压标注位置 |
| `tools/check_env.py` | **不改** | 环境自检 |
| `tools/test_skidl_kicad.py` | **不改** | KiCad 联动冒烟测试 |
| `tools/diag_ngspice.py` | **不改** | ngspice 诊断 |
| `tools/diag_server.py` | **不改** | PySPICE Server 诊断 |
| `circuits/example_amp.py` | **改** → `your_circuit.py` | 电路拓扑、模型、参数 |
| `circuits/example_amp_skidl.py` | **改** → `your_circuit_skidl.py` | 电路拓扑 + `simulate()` 指标计算 |
| `simulations/sim_subprocess.py` | **改** → `sim_your_circuit.py` | import 路径、节点名、标题 |
| `tools/optimize_template.py` | **改** → `optimize_your_params.py` | BOUNDS、objective()、sch_name |
| `tools/draw_schematic.py` | **改** | 器件和连接（做文档插图用） |
| `tools/run_iteration_report.py` | **基本不改** | 新拓扑时只需换 import 目标和默认参数 |
| `pyproject.toml` | **改** | `name` 字段改成你的工程名 |
| `AGENTS.md` | **不改** | Codex 入口：硬性规则 + 指回本 README |
| `.trae/skills/...` | **不改** | TRAE 的先调研后设计 skill |

---

## 3. 快速开始：用 Template 新建一个电路工程

### Step 0. 拷贝 template

```powershell
# 假设新工程叫 my_filter，放在 D:\projects\my_filter
Copy-Item -Recurse D:\01_lixuan\01_AI\00_Project_Template\circuit-generation-template D:\projects\my_filter
cd D:\projects\my_filter
```

### Step 1. 初始化 Python 环境

```powershell
# 创建 Python 3.12 虚拟环境 + 安装依赖（uv 会自动下载 Python 3.12）
uv venv --python 3.12
uv sync
```

### Step 1.5 采集设计需求（**新工程第一步：先说清你要什么** ✨）

```powershell
uv run python tools\collect_spec.py
```

这是一个**对话式需求采集器**，不用学任何格式：
- 你用自然语言说大方向（"做一个音频前置放大器"），它自动识别电路类型
- 然后像聊天一样追问关键指标：增益多少？带宽？电源电压？用什么器件？
- 不确定的直接说"你建议"或"不确定"，它给参考值
- 最后总结确认，生成 `spec.md`（人读）+ `spec.json`（机读）

```powershell
# 演示模式（不交互，看输出效果）
uv run python tools\collect_spec.py --demo

# 交互模式（推荐）
uv run python tools\collect_spec.py
```

生成的 `spec.json` 后续可以被 `optimize_template.py` 和 `report.py` 读取，
知道该优化什么指标、展示哪些需求 vs 实际的对比。

> 💡 支持的电路类型：放大器 / 滤波器 / 振荡器 / 比较器 / 稳压电源 / 通用。
> 新增类型只需在 `collect_spec.py` 的 `CIRCUIT_TEMPLATES` 里加一个模板。

### Step 2. 环境自检

```powershell
uv run python tools\check_env.py
```

应全部 `[OK]`。若 `ngspice`/`KiCad` 显示 `[MISS]`，回到第 1 节配环境变量。

### Step 3. 验证 KiCad 联动

```powershell
uv run python tools\test_skidl_kicad.py
```

应输出 `✓ KiCad symbol 库加载成功` + `✓ ERC 通过` + 生成 `.kicad_sch`。

### Step 4. 跑范例电路（确认工具链通）

```powershell
# PySPICE 原生版（打印 netlist，不依赖 ngspice）
uv run python circuits\example_amp.py

# 子进程模式 DC+AC 仿真（依赖 ngspice_con）
uv run python simulations\sim_subprocess.py

# SKiDL 版完整流程（构建 + ERC + 导出 .net/.kicad_sch/.sp + 仿真）
uv run python circuits\example_amp_skidl.py
```

范例预期结果：DC 工作点 Vgs≈1.32V/Vds≈3.59V（饱和区✓），AC 增益≈41.8 dB。

### Step 4.5 交互可视化报告（**看"中间调成什么样子"最推荐的方式** ✨）

完全不改工具链，只要一个命令就在浏览器里打开一份自包含的 HTML 报告，包含：
- **标注原理图**：R1/Rd 数值、GATE/DRAIN/SRC 节点电压、MOS 工作区 ✅/❌ 直接画在图上
- **Bode 图**：ECharts 交互图，扫 -3dB 带宽、@1kHz 增益标记
- **收敛曲线**：优化全过程增益 dB + R1/Rd 参数随迭代变化（支持悬停、缩放）
- **指标卡 + 迭代日志表格**

```powershell
# ① 手动调参（想试 R1=300k Rd=6k？直接给参数，10 秒出一份报告）
uv run python tools\run_iteration_report.py --r1 300000 --rd 6000

# ② 用默认初值（R1=220k Rd=4.7k）
uv run python tools\run_iteration_report.py

# ③ 从 optimize_template.py 已跑过的 opt_result.json 出最终报告
uv run python tools\run_iteration_report.py --from-opt

# ④ 输出位置自定义
uv run python tools\run_iteration_report.py --r1 212974 --rd 15000 --out simulations\trial.html
```

默认都输出到 `simulations/report.html`，浏览器双击打开即可；`optimize_template.py` 跑完会自动 `os.startfile()` 调默认浏览器打开。

> 💡 你优化参数到一半不想再看干巴巴的打印日志，就把上一轮最优参数用 `①` 方式跑一下——立刻在一张图上看到**所有节点电压 + MOS 有没有越界饱和区 + 频响曲线**，不用再猜数值。

### Step 5. 开始写你自己的电路

见下一节"开发新电路的 8 步流程"（**Step 0 先调研现有设计，硬性前置**）。

---

## 4. 开发新电路的 8 步流程

```
Step 0  调研现有设计（research-first，硬性前置 ⭐⭐）
        检索专利 / 论文 / 教材 / 厂商资料（datasheet、app note）中的类似设计
        综述对比 → 选定参考拓扑 → 写清继承什么/改什么/为什么
        参考专利必须提供专利号 + 综述 + 原文链接
        调研结果落盘为工程根目录 research.md，经用户确认后才进入 Step 1
        详见 .trae/skills/circuit-research-first/SKILL.md
        （TRAE 里自动生效；Codex 里由本工程根目录的 AGENTS.md 强制同一规则）
        ↓
Step 1  手绘原理图（草稿）
        明确拓扑/器件/参数初值/设计目标（增益/带宽/噪声/功耗等）
        ↓
Step 2  写 PySPICE 原生版电路
        复制 circuits/example_amp.py → circuits/your_circuit.py
        改 build_example_amp → build_your_circuit（拓扑/模型/参数）
        打印 netlist 核对拓扑（本步不依赖 ngspice）
        ↓
Step 3  跑 DC 工作点
        复制 simulations/sim_subprocess.py → sim_your_circuit.py
        改 import 路径 + 节点名列表 + 工作区判断条件
        核对偏置：BJT 的 Vce/Vbe、MOS 的 Vds/Vgs 是否在工作区
        工作点不对 → 调电阻/电流，不跑 AC
        ↓
Step 4  跑 AC/Tran 仿真
        核对增益/带宽/相位裕度/波形
        指标达标后进入下一步
        ↓
Step 5  写 SKiDL KiCad 版电路
        复制 circuits/example_amp_skidl.py → circuits/your_circuit_skidl.py
        改 build_example_amp_skidl → build_your_circuit_skidl
        每个 Part 维护 SPICE_* 字段（见 §6 字段约定）
        运行确认 ERC 通过、.net/.kicad_sch/.sp 都能导
        跑 export_spice → ngspice → 结果要和 Step 3/4 的 PySPICE 版一致
        （不一致就查 SPICE_* 字段 / SPICE_PinMap — 最常见错误源）
        ↓
Step 6  写参数优化
        复制 tools/optimize_template.py → tools/optimize_your_params.py
        改 import / BOUNDS / X0 / objective() / sch_name
        改 simulate() 里的指标计算（vgs/vds/gain → 你的指标）
        先手动跑一次初始点评估，确认通了再跑 minimize
        ↓
Step 6.5 【看中间态】跑到一半就出可视化报告
        优化会打印大量 [iter N] 行，肉眼看很痛苦
        随时 Ctrl+C 停，用已经产生的 opt_log.csv / opt_result.json 生成报告：
          uv run python tools\run_iteration_report.py --from-opt --out simulations\iter17_report.html
        或挑某一组参数单独试：
          uv run python tools\run_iteration_report.py --r1 300000 --rd 6000
        原理图上会直接标注：Vgate/Vdrain/Vsrc/Vgs/Vds + MOS 饱和区✓✗
        ↓
Step 7  回写原理图 + 验证
        regenerate_schematic(top_name="your_circuit_skidl")
        verify_final() 用优化后参数重跑，结果与 opt_result.json 一致
        优化脚本最后**自动生成并打开** simulations/report.html（浏览器）
        KiCad 里打开 .kicad_sch，目测器件值对 + 确认 SPICE_* 字段
```

---

## 5. spice_utils.py 提供的通用函数（不改，直接 import）

这是 template 的核心价值。以下函数**与具体电路无关**，已内置 ngspice-46 + numpy 2.x + PySPICE 1.5 的所有兼容性 patch：

```python
from circuits.spice_utils import (
    NGSPICE_CON,           # ngspice_con.exe 路径常量
    export_spice,          # ⭐ SKiDL Circuit → .sp 文件（含 .op/.ac 控制）
    run_ngspice,           # ⭐ 调 ngspice_con -b -r 跑仿真
    split_simulations,     # ⭐ 把混合 .sp 拆成 op/ac 两份（避免 rawfile 覆盖）
    parse_rawfile,         # ⭐⭐ ngspice rawfile 解析（兼容 ASCII + DC/AC/Tran）
    set_sim_log_path,      # 设置迭代日志 CSV 路径
    append_log_row,        # 追加一行到 CSV
    print_dc_op,           # 打印 DC 工作点（通用）
    print_ac_response,     # 打印 AC 频响（通用）
    _value_to_spice,       # "4.7k" → "4700"（单位转换）
    _net_spice,            # pin → SPICE 节点名（GND→0）
)
```

### 典型用法（新工程的评估函数骨架）

```python
from circuits.spice_utils import (
    export_spice, run_ngspice, split_simulations,
    parse_rawfile, set_sim_log_path, append_log_row,
)
import numpy as np
import tempfile, os

def evaluate(r, c, iter_id=None):
    """给定参数 → 构建 → 仿真 → 返回指标字典。"""
    work_dir = tempfile.mkdtemp(prefix="sim_")
    circ = build_my_circuit(r, c)

    # 1. 导出 SPICE + 拆分 op/ac
    spice_path = os.path.join(work_dir, "sim.sp")
    export_spice(circ, spice_path)
    op_sp, ac_sp = split_simulations(spice_path)

    # 2. 跑仿真
    ret_op, _, _ = run_ngspice(op_sp)
    ret_ac, _, _ = run_ngspice(ac_sp)

    # 3. 解析结果
    dc, _ = parse_rawfile(op_sp.replace(".sp", ".raw"))
    ac, _ = parse_rawfile(ac_sp.replace(".sp", ".raw"))

    # 4. 计算你的设计指标（这里以截止频率为例）
    freq = np.asarray(ac["frequency"]).ravel().real
    mag  = np.abs(np.asarray(ac["v(out)"]).ravel())
    idx  = int(np.argmin(np.abs(mag - mag[0]/np.sqrt(2))))
    f_cutoff = float(freq[idx])

    # 5. 日志
    print(f"[iter {iter_id}] R={r:.0f} C={c:.2e} f_cutoff={f_cutoff:.1f} Hz")
    append_log_row([iter_id, r, c, f_cutoff])

    return {"f_cutoff": f_cutoff, "ret_op": ret_op, "ret_ac": ret_ac}
```

### 内置的兼容性 patch（无需手动处理）

| # | 问题 | 解决方式 |
|---|---|---|
| 1 | ngspice-46 输出 ASCII rawfile（`Values:` 块），PySPICE 1.5 只认 `Binary:` | `parse_rawfile()` 自写解析器，直接读 ASCII |
| 2 | ngspice-46 额外噪音行（`Note:`/`Command:`/`Using SPARSE`） | 解析时只提取标准 header 字段 |
| 3 | numpy 2.x 移除 `np.fromstring` | 本模块不依赖 PySPICE 原生 rawfile 解析 |
| 4 | numpy 2.x 不允许 `float(1维数组)` | 调用方用 `float(np.asarray(x).item())`（见范例） |

---

## 6. SPICE 字段约定（SKiDL Part → SPICE netlist）

在 SKiDL 版电路里，每个 `Part` 的 `fields` 字典中写入以下字段，`export_spice()` 会读取它们生成 SPICE netlist：

| 字段 | 必填 | 示例 | 说明 |
|---|---|---|---|
| `SPICE_Prefix` | 是 | `"R1"`/`"M1"`/`"Vdd"` | 实例名，R/C/M/V 开头对应 SPICE 器件类型 |
| `SPICE_Value` | 二端器件 | `"4700"` | 纯数字数值（无单位），优先用这个 |
| `SPICE_Type` | 多端器件 | `"VDC"`/`"VAC"`/`"MOS_N"` | 器件类型标识 |
| `SPICE_DC` | 电压源 | `"5"` | DC 电压值 |
| `SPICE_AC` | AC 源 | `"1"` | AC 幅值 |
| `SPICE_ModelName` | 有源器件 | `"BSS138"` | 对应 `.model` 名 |
| `SPICE_Model` | 有源器件 | `".model BSS138 NMOS (...)"` | 完整模型定义行 |
| `SPICE_PinMap` | 多引脚 | `"D:3 G:1 S:2 B:S"` | Pin 名 → KiCad pin 号映射 |
| `SPICE_Skip` | 跳过 | `"1"` | 电源符号等不参与仿真 |

### 已验证的 KiCad symbol 映射

| 器件 | Part 调用 | 关键字段 |
|---|---|---|
| 电阻 | `Part("Device", "R", value="4.7k")` | `SPICE_Prefix="R1"`, `SPICE_Value="4700"` |
| 电容 | `Part("Device", "C", value="10uF")` | `SPICE_Prefix="C1"`, `SPICE_Value="1e-5"` |
| MOSFET NMOS | `Part("Transistor_FET", "BSS138")` | `SPICE_Type="MOS_N"`, `SPICE_Prefix="M1"`, `SPICE_PinMap="D:3 G:1 S:2 B:S"` |
| DC 电压源 | `Part("Simulation_SPICE", "VDC", value="5V")` | `SPICE_Type="VDC"`, `SPICE_DC="5"` |
| AC 信号源 | `Part("Simulation_SPICE", "VSIN", value="AC 1")` | `SPICE_Type="VAC"`, `SPICE_AC="1"` |
| GND 符号 | `Part("power", "GND")` | `SPICE_Skip="1"` |

> 新器件类型：在 `spice_utils.py` 的 `export_spice()` 里加一个 `elif` 分支。

---

## 7. 常用命令速查

```powershell
# ⭐⭐【需求采集】对话式引导，自然语言→spec.md/json（新工程第一步）
uv run python tools\collect_spec.py
uv run python tools\collect_spec.py --demo          # 演示模式（不交互，看输出效果）

# 环境自检
uv run python tools\check_env.py

# KiCad 联动测试
uv run python tools\test_skidl_kicad.py

# 范例：PySPICE 原生版（打印 netlist）
uv run python circuits\example_amp.py

# 范例：子进程 DC/AC 仿真 + Bode 图
uv run python simulations\sim_subprocess.py

# 范例：SKiDL 版完整流程
uv run python circuits\example_amp_skidl.py

# 参数优化（完整，~99s）
uv run python tools\optimize_template.py

# 跳过优化，用已有 opt_result.json 重生原理图 + 验证（几秒）
uv run python tools\optimize_template.py --regen-only

# schemdraw 原理图
uv run python tools\draw_schematic.py

# ⭐ 带节点电压/MOS工作区标注的原理图（SVG + PNG）
uv run python tools\schemdraw_annotated.py --r1 212974 --rd 15000 --vgs 1.317 --vds 0.510 --sat 1

# ⭐⭐【交互调参可视化】手动给参数 → 仿真 → 浏览器开 HTML 报告
uv run python tools\run_iteration_report.py --r1 300000 --rd 6000

# ⭐⭐ 从已有的 opt_result.json / opt_log.csv 生成最终报告
uv run python tools\run_iteration_report.py --from-opt

# ngspice 诊断（报错时跑）
uv run python tools\diag_ngspice.py
uv run python tools\diag_server.py
```

---

## 8. 踩坑速查（12 个，已全部在 template 代码里规避）

| # | 现象 | 根因 | 解决 |
|---|---|---|---|
| 1 | `Circuit.__init__() takes 1 positional argument but 2 were given` | 误用 `skidl.pyspice.Circuit` | 用 `PySpice.Spice.Netlist.Circuit` |
| 2 | `missing 1 required positional argument: 'modele_type'` | PySPICE 特有拼写 | `modele_type="NMOS"`（不是 `type`） |
| 3 | `Node name 'in' is a Python keyword` | `in` 是关键字 | 节点名用 `vin`/`vout` |
| 4 | `ValueError: Incorrect variation type` | AC 参数顺序错 | `simulator.ac("dec", 10, 1, 1e7)` |
| 5 | `FileNotFoundError: [WinError 2]` | ngspice 不在 PATH | 装 ngspice + 配 PATH |
| 6 | `NameError: The number of points was not found` | 用了 `ngspice.exe`（交互版） | 改用 `ngspice_con.exe` |
| 7 | `NameError: Cannot locate binary data` | ngspice-46 输出 ASCII | `parse_rawfile()` 已处理 |
| 8 | `NameError: Expected label Circuit instead of Note` | ngspice-46 噪音行 | `parse_rawfile()` 已过滤 |
| 9 | `np.fromstring` 不存在 | numpy 2.x 移除 | 不依赖 PySPICE 原生解析 |
| 10 | `TypeError: only 0-dimensional arrays can be converted` | numpy 2.x 禁 `float(1维)` | 用 `float(np.asarray(x).item())` |
| 11 | `incorrect model type` | MOSFET 实例名以 Q 开头 | `fields["SPICE_Prefix"] = "M1"` |
| 12 | `.kicad_sch` 文件名错 | `generate_schematic` 用脚本名做文件名 | 传 `top_name="your_name"` |
| 13 | `[Errno 13] Permission denied: xxx.log / xxx.erc` | SKiDL 默认把日志写在调用脚本的目录（只读目录 / 沙箱受限目录） | 新脚本必须先 `from tools._envinit import setup_env; setup_env()` 再 `import skidl`（`setup_env()` 会尝试把日志重定向到 `%TEMP%\skidl_logs\pid*`）。注意：`generate_netlist()` / `generate_schematic()` 仍可能在**当前工作目录**留下 `.log`/`.erc`/`-erc.rpt`/`*_sklib.py`，属正常产物，新工程建议 gitignore 或定期清理 |
| 14 | `NameError: name 'dataIndex' is not defined`（生成 HTML 时） | Python f-string 的 `{dataIndex}` 被解析成 Python 占位符 | report.py 已改为 `function(p){ return satColors[p.dataIndex]; }` 形式（不要在 f-string 里写 JS 箭头函数） |
| 15 | 新开的 PowerShell 终端 SKiDL 找不着 symbol 库 | 没继承用户级环境变量 | `setup_env()` 自动兜底，硬写死 `KICAD10_SYMBOL_DIR / KICAD9_SYMBOL_DIR / KICAD_SYMBOL_DIR` 三个变量（在任何脚本里 import 即生效） |

---

## 9. 扩展新器件类型

如果 `export_spice()` 不认识你的器件（输出 `* [unknown]`），在 `circuits/spice_utils.py` 的 `export_spice()` 函数里加一个 `elif` 分支：

```python
# 例：BJT NPN
elif spice_type == "BJT_NPN" or (pname == "BC547"):
    pinmap = {}
    for pin in p.pins:
        pinmap[pin.name or pin.num] = _net_spice(pin)
    c = pinmap.get("C") or _net_spice(p["C"])  # 集电极
    b = pinmap.get("B") or _net_spice(p["B"])  # 基极
    e = pinmap.get("E") or _net_spice(p["E"])  # 发射极
    model = p.fields.get("SPICE_ModelName", p.value or "NPN")
    # SPICE BJT: Qxxx collector base emitter [substrate] model
    lines.append("%s %s %s %s %s" % (instance_name, c, b, e, model))
    model_line = p.fields.get("SPICE_Model")
    if model_line and model_line not in model_lines:
        model_lines.append(model_line)

# 例：二极管
elif spice_type == "DIODE" or (pname == "1N4148"):
    a = _net_spice(p["A"])  # 阳极
    k = _net_spice(p["K"])  # 阴极
    model = p.fields.get("SPICE_ModelName", p.value or "D")
    lines.append("%s %s %s %s" % (instance_name, a, k, model))
```

---

## 10. 版本信息

| 组件 | 实测版本 | 备注 |
|---|---|---|
| Python | 3.12.13 | uv 隔离，不用系统 3.14 |
| skidl | 2.3.0 | KiCad 10 symbol 库支持 |
| pyspice | 1.5 | 兼容性 patch 已内置 |
| numpy | 2.5.1 | 2.x 破坏性变更已适配 |
| scipy | 1.18.0 | Nelder-Mead 优化 |
| ngspice | 46 | 子进程模式，ASCII rawfile |
| KiCad | 10.0.5 | 223 个 symbol 库 |

> 关键：Python 必须 3.12，ngspice 必须 `ngspice_con.exe`，KiCad symbol 库必须设 `KICAD10_SYMBOL_DIR`，生成原理图必须传 `top_name`。
