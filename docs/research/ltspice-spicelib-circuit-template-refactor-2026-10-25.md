---
title: circuit-generation-template 迁移到 SpiceLib + LTspice MCP 的评估
doc_type: research
subject: ltspice-spicelib-circuit-template-refactor
snapshot_date: 2026-10-25
archived_date: 2026-10-25
sources: [local-template-source, spicelib-upstream-source, ltspice-mcp-live-test, adi-ltspice-reference]
tags: [eda, circuit-simulation, tool-evaluation, spice, ltspice, mcp, python, verification]
superseded_by: docs/research/ltspice-only-circuit-template-plan-2026-10-25.md
---

> 本文评估“是否重构”和“怎样分层”，不包含实际模板代码改动。

# circuit-generation-template 迁移到 SpiceLib + LTspice MCP 的评估

## 0. 结论

`[事实]` 当前模板的仿真链路是：

```text
PySPICE / SKiDL
  -> circuits/spice_utils.py 自写导出、拆分、运行、ASCII RAW 解析
  -> ngspice_con
  -> scipy / report
```

`[事实]` 当前 `circuits/spice_utils.py` 有 401 行，硬编码
`C:\Spice64\bin\ngspice_con.exe`，RAW 解析只实现 `Values:` ASCII，
Binary 明确未实现；`split_simulations()` 会删除 `.tran`，但只把 `.ac`
加回。

`[事实]` 当前仓库没有自动化测试，只有 `tools/test_skidl_kicad.py`
这一条 KiCad 联动冒烟脚本。

`[事实]` 已接入的 LTspice MCP 当前处于 headless/background 模式，
版本为 LTspice 26.1.1，可打开 `.cir/.net/.sp`、运行仿真、读取 log、
查询 RAW 信号并把 RAW 导出为 SQLite。

`[事实]` 本次用临时 RC `.cir` 完成了实测：仿真成功，生成 1055 点
Transient RAW，包含 `V(in)`、`V(out)`、`I(C1)`、`I(R1)`、`I(V1)`，
`.meas TRAN vout_pp PP V(out)` 返回 `0.0244948994368`。

`[推断]` 技术上可行，且 SpiceLib 比当前自写工具层成熟。但官方 LTspice
MCP 不是 Python 进程内仿真库，不能也不应成为 scipy 优化循环的运行时
依赖。

`[建议]` 采用混合架构：

- 保留 PySPICE/SKiDL 作为电路对象建模与 KiCad 原理图层；
- 用 SpiceLib 替换自写仿真运行和 RAW 解析；
- LTspice 作为首选后端，ngspice 保留为可替换后端；
- LTspice MCP 只作为 Codex 的交互、诊断、人工验收入口。

---

## 1. “SpiceLib + LTspice MCP”不是一个运行时

| 层 | SpiceLib | LTspice MCP |
|---|---|---|
| 调用方 | Python 脚本、优化器、CI | Codex/MCP 宿主 |
| 执行方式 | Python API 直接启动 LTspice CLI | MCP 工具调用 |
| 能否被 scipy 同步调用 | 可以 | 不适合 |
| 是否依赖 Codex 会话 | 否 | 是 |
| 适合用途 | 批处理、优化、可复现运行 | 交互调试、复现实验、人工验收 |
| 是否拥有电路对象模型 | 不拥有，主要编辑网表 | 不拥有 |

`[推断]` 把 MCP 放进核心仿真函数会造成三个问题：

1. 普通 Python 进程和 CI 无法运行；
2. 每次仿真都要跨越 Agent/MCP 边界，难以支撑优化循环；
3. 同一网表可能同时被 Python 和 MCP 写入，出现状态所有权冲突。

`[建议]` 两者共用的唯一事实源应是磁盘产物：

```text
<project>/simulations/<run>/circuit.cir
<project>/simulations/<run>/circuit.raw
<project>/simulations/<run>/circuit.log
```

Python 负责生产这些文件，MCP 默认只读它们。

---

## 2. 推荐目标架构

```text
SKiDL / PySPICE circuit model
  -> export_spice / netlist writer
  -> backend-neutral .cir
  -> SpiceLib SimRunner
       -> LTspice backend (default)
       -> ngspice backend (fallback)
  -> SpiceLib RawRead + LTSpiceLogReader
  -> metrics
  -> scipy / optuna
  -> HTML report

Codex
  -> LTspice MCP
  -> open / inspect / run / diagnose the same artifacts
```

### 必须保留

- PySPICE 的器件、节点、单位对象模型；
- SKiDL + KiCad 的 `.kicad_sch`、ERC 和元件字段；
- `collect_spec.py`、优化目标、报告层；
- 可独立于 Codex 运行的 CLI 路径。

### 应该替换

- `run_ngspice()` 的硬编码子进程；
- `parse_rawfile()` 的 ASCII-only 解析；
- `split_simulations()` 的字符串正则拆分；
- `diag_server.py` 这类 PySPICE 专用诊断入口。

### 暂不替换

- `export_spice()` 的 SKiDL Part -> 网表映射；
- Schemdraw 示意图和 HTML 报告；
- scipy 优化框架；
- KiCad 原理图生成。

---

## 3. LTspice 的选择价值

`[事实]` SpiceLib 的 LTspice 适配器会自动探测
`C:/Program Files/ADI/LTspice/LTspice.exe`，使用方法为：

```text
LTspice.exe -Run -b <netlist>
```

`[事实]` LTspice 原生支持 `.op/.ac/.tran/.dc/.noise/.tf/.four`
和 `.meas`，并有成熟的波形查看、步进结果和 `Fast Access` 格式。

`[推断]` 对这个模板最有价值的 LTspice 能力是：

1. 使用 ADI/Linear 官方器件模型，减少手工 SPICE 模型误差；
2. 更好的模拟电路收敛和错误诊断；
3. `.meas` 直接定义指标，与 SpiceLib log reader 配合；
4. MCP 可直接把 `.cir` 打开给 Codex/人工检查。

`[反对意见]` 如果模板主要仍是 BSS138 级别的小电路，LTspice
带来的数值收益不足以抵消专有软件依赖。此时重构的收益主要是删掉
自写 RAW/runner 代码，而不是 LTspice 本身。

---

## 4. 不建议自动生成 LTspice `.asc`

`[事实]` MCP 能读写 `.asc`，但 LTspice 官方参考要求先理解
`SCHEMATIC-REFERENCE.md` 的符号、坐标、连线与层次格式。

`[推断]` 在本模板中，`.asc` 是第二份原理图表示。当前已经有
`.kicad_sch` 作为设计交付物；再自动生成 `.asc` 会引入坐标、
symbol lib、网络标签和版本兼容风险。

`[建议]` 第一阶段只生成 `.cir`：

- `.kicad_sch`：给人看的 EDA 原理图；
- `.cir`：给 LTspice/ngspice 跑的仿真输入；
- `.asc`：以后确实需要 LTspice GUI 原生工程时再做，不作为首阶段门槛。

---

## 5. 文件级改动面

| 文件 | 改动 |
|---|---|
| `pyproject.toml` | 增加固定版本 `spicelib`；保留 PySPICE/SKiDL |
| `circuits/simulation_backend.py` | 新增 backend 协议和结果数据类型 |
| `circuits/spicelib_backend.py` | 新增 LTspice/ngspice 适配、RAW、log 读取 |
| `circuits/spice_utils.py` | 保留网表导出；退役 runner/parser；必要时保留兼容 shim |
| `circuits/example_amp_skidl.py` | `simulate()` 改调新 backend |
| `simulations/sim_subprocess.py` | 改为 backend-neutral 示例 |
| `tools/report.py` | 不再直接 import `run_ngspice/parse_rawfile` |
| `tools/optimize_template.py` | 只替换仿真调用，不重写优化器 |
| `tools/check_env.py` | 增加 SpiceLib、LTspice 26.x、MCP 可选检查 |
| `AGENTS.md` | 增加“Python 是运行时，MCP 是交互面”的硬规则 |
| `README.md` | 重写环境、命令、LTspice/ngspice 双后端说明 |

`[推断]` 最小可行重构约 2–4 个工程日；包含双后端、Tran、多步 RAW、
报告迁移和验收测试约 5–8 个工程日。这个估算不含自动生成 `.asc`。

---

## 6. 验收标准

必须同时满足：

1. 现有 BSS138 共源放大器的 DC 工作点和 AC 指标与当前基线一致；
2. SpiceLib 能读取 LTspice Binary RAW、复数 AC 和 `.step` 结果；
3. Tran 不再被 `split_simulations()` 静默删除；
4. scipy 优化仍可无 Codex、无 GUI、无网络运行；
5. LTspice 失败、收敛错误和超时都能返回结构化错误；
6. MCP 可以 open 同一份 `.cir`、运行并读取同样信号；
7. `.kicad_sch`、ERC、参数回写和 HTML 报告不回退。

`[建议]` 先做一个只覆盖 OP/AC/Tran 的后端 PoC，不要同时重构
原理图、优化器和报告层。PoC 通过后再迁移正式模板。

---

## 7. 最强反对意见

`[反对意见]` 这个重构可能只是在增加两个新依赖：LTspice 已由 MCP
控制，SpiceLib 只替换已有代码；如果当前模板的 ngspice 路径已经稳定，
收益可能不足以覆盖双后端、许可证、Windows 依赖和测试成本。

`[回应]` 反对意见成立的前提是模板只服务当前这一个简单电路。一旦需要
Tran、Noise、`.step`、厂商模型或 Agent 参与调参，现有的自写 RAW
解析和硬编码 ngspice 会持续成为技术债。因此应先做 PoC，并以指标
等价、无 GUI 运行和失败可观测作为放行门槛。

---

## 8. 最终建议

`[建议]` 批准重构，但只批准“替换仿真基础设施”，不批准“重写建模、
优化和报告”。

具体顺序：

1. 固定 SpiceLib 版本，建立 backend 协议；
2. 保留当前 ngspice backend 作为回归基线；
3. 增加 LTspice backend；
4. 用 SpiceLib RawRead + `LTSpiceLogReader` 统一结果；
5. 将 MCP 写入 `AGENTS.md` 作为交互/诊断路径；
6. PoC 达标后，再更新模板 README 和正式示例。
