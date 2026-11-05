---
title: LTspice-only circuit-generation template redesign plan
doc_type: design-plan
subject: ltspice-only-circuit-template
snapshot_date: 2026-10-25
archived_date: 2026-10-25
status: superseded
sources: [user-decisions, local-template-source, spicelib-upstream-source, ltspice-mcp-live-test, adi-ltspice-reference]
tags: [eda, circuit-simulation, tool-evaluation, spice, ltspice, mcp, python, verification]
supersedes: docs/research/ltspice-spicelib-circuit-template-refactor-2026-10-25.md
superseded_by: docs/research/ltspice-circuit-generation-template-workflow-plan-2026-10-25.md
---

# LTspice-only circuit-generation template redesign plan

> 本文件是按用户最新约束重做的方案，不改动现有 `#1 circuit-generation-template`。

## 1. 已采纳的约束

1. 新模板不再依赖 KiCad、PySPICE、SKiDL。
2. 外部工具只有 LTspice 和已接入的 LTspice MCP；Python 只用 SpiceLib 作为仿真适配层。
3. LTspice MCP 负责初始化和故障诊断，SpiceLib 负责确定性调参迭代。
4. LTspice 是唯一仿真后端。除非未来出现不可替代的能力，否则不引入 ngspice。
5. 不直接修改 `#1`。先创建 `#8 ltspice-circuit-generation-template` 或同名新模板，完整跑通一次后再把 `#1` 标记为 obsolete。
6. 模板范围仍然是“电路生成 -> 仿真 -> 参数优化 -> 结果”，不承担 PCB layout、Gerber、BOM 或生产制造。

## 2. 责任边界

| 层 | 负责 | 不负责 |
|---|---|---|
| Codex + LTspice MCP | 需求理解、初始 `.asc` 生成、GUI 打开、网表检查、故障诊断、修复建议 | scipy 迭代、批量运行、CI |
| SpiceLib | 从 `.asc` 生成网表、修改参数、启动 LTspice、读取 RAW/log、批量和优化调用 | 自动设计拓扑、画漂亮的 `.asc` |
| LTspice | 网表生成、仿真、波形查看、`.meas`、厂商模型 | 高层参数优化、版本化工作流 |
| Python 脚本 | 参数边界、目标函数、日志、报告、退出码 | 直接调用 MCP |

关键原则：

```text
MCP 写设计，Python 跑迭代；MCP 诊断失败，Python 负责可复现重跑。
```

## 3. 最小工具集

### 保留

- LTspice 26.x
- 已接入的 LTspice MCP
- Python 3.12 + uv
- `spicelib==1.6.4`
- `numpy`
- `scipy`
- `pytest`（仅开发依赖）

### 移除直接依赖

- `pyspice`
- `skidl`
- KiCad 10 及其 symbol 库
- `schemdraw`
- 直接使用的 `matplotlib`
- `optuna`
- `pandas`
- `sympy`

说明：`spicelib` 自身可能传递安装 `matplotlib`、`psutil`、`clipin`，这不是新模板直接使用的工具面。

## 4. 数据流与唯一事实源

```text
spec.md
  -> Codex + LTspice MCP
  -> design.asc
  -> SpiceLib LTspice.create_netlist()
  -> design.net
  -> SpiceLib SimRunner
  -> design.raw / design.log
  -> SpiceLib RawRead + LTSpiceLogReader
  -> metrics.json / opt_log.csv
  -> report.html

参数文件 params.json -> params.inc
design.asc 只引用 {R1}/{C1} 等参数，不在每轮优化时改几何
```

### 文件职责

- `design.asc`：人类可看的 LTspice 原理图，是拓扑的源文件；使用 ASCII 值，`u` 而不是 `µ`。
- `params.json`：参数名、初值、范围、单位。
- `params.inc`：由 `params.json` 生成的 LTspice `.param` 文件。
- `design.net`：由 `design.asc` 生成，禁止手工编辑。
- `runs/<iteration>/`：每轮不可变输入、RAW、log、metrics。
- `diagnostics/<iteration>/`：失败时复制出的修复现场，AI/MCP 只在这里检查。

## 5. 初始化 Gate

AI 通过 MCP 生成 `.asc` 是可行的，但官方参考明确指出，涉及坐标、旋转、连线的自动 schematic 修改容易出错。因此初始化必须有一个硬门禁：

1. Codex 读取 `SCHEMATIC-REFERENCE.md`。
2. 从已知 `.asc` 模板开始；新拓扑才让 AI 从头写。
3. MCP `set_design_content` 写入完整的 `.asc`。
4. MCP `get_schematic_netlist` 成功。
5. 在 LTspice GUI 中打开 `.asc`，用户目测符号、连线、电源和地。
6. 检查生成的 `.net`：元件数、节点名、地、源、无意中的 `NC_*` 和短路。
7. 通过后才冻结拓扑哈希，进入 SpiceLib 迭代。

如果第 4–6 步不能稳定通过，降级方案是：

- 使用预置的、人工验证过的 `.asc` 模板库；
- 只让 AI 修改 `SYMATTR Value` 和 `TEXT` 指令，不改几何；
- 或者接受只有 `.cir` 和波形、不生成图形化原理图。

## 6. 初始化与优化的交接

### MCP 初始化

- 产出 `design.asc`、`spec.md`、`params.json`。
- `.asc` 中的可调值写成参数引用，例如 `{R1}`、`{Rd}`。
- `.asc` 中包含 `!.include params.inc` 或等效参数入口。
- 生成并保存 `design.net`。
- 不把 `.raw` 或 log 当作源文件。

### SpiceLib 迭代

1. 读取 `params.json`。
2. 生成新的 `params.inc`。
3. 复制 `design.net` 到 `runs/<iteration>/circuit.net`。
4. 用 SpiceLib `SpiceEditor` 为当前分析添加 `.op`、`.ac` 或 `.tran` 以及 `.meas`。
5. 用 `SimRunner` 或 `LTspice.run()` 执行一次。
6. 用 `RawRead` 读取波形，用 `LTSpiceLogReader` 读取 `.meas`。
7. 计算 objective，交给 scipy。
8. 记录参数、指标、退出码和产物路径。

优化期间禁止改动 `design.asc`；否则拓扑和测量含义会漂移。

## 7. 失败诊断协议

当仿真失败或优化连续没有改善时：

1. Python 把该轮目录复制到 `diagnostics/<iteration>/`。
2. 标记 `failure.json`，记录返回码、LTspice log 摘要、参数和 objective 历史。
3. Codex 通过 MCP 打开诊断副本，不打开 canonical 文件。
4. AI 检查：
   - 收敛错误；
   - 浮空节点和电源回路；
   - `.param` / `.include` 路径；
   - `.meas` 语法；
   - 模型文件缺失；
   - 非物理参数或初始条件。
5. AI 输出 `repair.patch.md` 或最小 `.asc` / `params.json` 变更建议。
6. 用户或主 agent 审核后，Python 从新参数重跑。

规则：AI 不得在优化器运行中静默修改 canonical `.asc`、`.net` 或 `params.json`。

## 8. 新模板目录

```text
ltspice-circuit-generation-template/
├── AGENTS.md
├── README.md
├── pyproject.toml
├── templates/
│   └── asc/
│       ├── rc_filter.asc
│       ├── common_source_amp.asc
│       └── charge_pump.asc
├── examples/
│   └── cs_amp/
│       ├── spec.md
│       ├── design.asc
│       ├── params.json
│       └── params.inc
├── sim/
│   ├── ltspice_backend.py
│   ├── evaluate.py
│   ├── optimize.py
│   ├── diagnostics.py
│   └── report.py
├── tools/
│   ├── check_env.py
│   └── check_netlist.py
└── tests/
    ├── test_netlist_contract.py
    ├── test_ltspice_backend.py
    ├── test_optimization.py
    └── test_failure_handoff.py
```

不建立通用 `SimulationBackend` 插件协议；只有一个 LTspice 适配器，等出现第二个真实后端再抽象。

## 9. 分阶段执行

### Gate 0：可行性验证

- 先打开 LTspice GUI，确认 MCP `status/attach` 绑定到可见 GUI；不要只在 headless 实例里验证“可视化”。
- 用 MCP 创建一个最小 `.asc`，其中至少包含一个 `{R1}` 参数引用和 `params.inc`。
- 执行 `get_schematic_netlist` 并在 GUI 打开。
- 用 SpiceLib 从同一份 `.asc` 生成 `.net` 并完成一次仿真。
- 人工确认图形、网表和波形。
- 通过后再建模板；不通过则改用模板库或 `.cir` 方案。

### Phase 1：新模板骨架

- 新建独立目录，不修改 `#1`。
- 加入最小依赖和 `check_env.py`。
- 不引入 PySPICE/SKiDL/KiCad。

### Phase 2：LTspice + SpiceLib 跑通

- 用 MCP 初始化的 `.asc` 生成 `.net`。
- 完成一次 `.op`、一次 `.ac`、一次 `.tran`。
- 用 RawRead 和 LTSpiceLogReader 读取结果。

### Phase 3：参数优化

- 把 R/C 等可调参数放进 `params.json`。
- 先做固定扫描，再做 scipy Nelder-Mead。
- 每轮写入独立 run 目录，保留 CSV 和 JSON。

### Phase 4：故障交接

- 人为制造一个非收敛或错误网表。
- 验证 MCP 能打开诊断副本、读取 log、定位错误。
- 验证 AI 的修复建议不会覆盖正在优化的 canonical 文件。

### Phase 5：验收与模板库状态

用当前 BSS138 共源放大器或一个真实工程完整跑一次：

- MCP 生成并让人确认 `.asc`；
- SpiceLib 跑完 DC/AC；
- 完成一次参数优化；
- 生成报告；
- 复现一次非收敛并由 MCP 定位；
- 通过后才更新 `TEMPLATES.md`，把 `#1` 标记为 obsolete，把新模板提升为推荐。

## 10. 验收条件

- 新模板不导入 `pyspice`、`skidl`、`kicad` 或 `schemdraw`。
- `.asc` 在 LTspice 中可打开、可生成网表、可仿真。
- 生成的 `.net` 与人工确认的拓扑一致。
- SpiceLib 能连续跑至少 10 个参数点，且每轮产物独立可追溯。
- LTspice 非收敛时，Python 不崩溃吞错，MCP 能打开诊断副本。
- 最终报告能链接到最终 `.asc`、`.raw`、`params.json` 和优化日志。
- `#1` 在所有 Gate 通过前保持原状。

## 11. 最强反对意见

`[反对意见]` 去掉 KiCad 会失去 ERC、可编程节点模型和 PCB 扩展路径；MCP 生成 `.asc` 的几何错误率也可能高于 KiCad 由代码生成原理图的路线。

`[回应]` 这个反对意见成立的前提是模板将来要承担真实 PCB/制造，或要求确定性生成复杂原理图。当前模板明确只做仿真与调参，因此可以把 KiCad 移除；但必须保留“网表契约检查 + LTspice GUI 人工确认”作为替代门禁。若以后需要 PCB、BOM 或制造，另建 EDA 模板，不把 KiCad 偷偷塞回本模板。

## 12. 当前建议

`[建议]` 先只做 Gate 0，不立刻生成完整模板。

Gate 0 的交付物：

1. 一个由 MCP 创建并由用户确认可读的 `.asc`；
2. 一份生成的 `.net`；
3. 一次成功仿真；
4. 一份短报告，说明 `.asc` 的哪些字段可由 AI 安全编辑、哪些必须人工确认。

Gate 0 通过后，再创建 `ltspice-circuit-generation-template` 并进入 Phase 1。
