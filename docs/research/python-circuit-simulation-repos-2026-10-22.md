---
title: Python 写代码做电路仿真的 GitHub 方案横向调研
doc_type: research
subject: python-circuit-simulation-repositories
snapshot_date: 2026-10-22
archived_date: 2026-10-23
sources: [github-repo-metadata, github-commit-atom, pypi-json, upstream-readme]
tags: [eda, circuit-simulation, tool-evaluation, python, spice, ai-agent, github]
---

> 快照式调研：stars、fork、最近提交和最新发布均取 2026-10-22 当时值。
> “近期热度”按最近 30/90 天提交节奏判断，不等同于 star 增长速度；未取得逐日 star 增量。

# Python 写代码做电路仿真的 GitHub 方案横向调研

## 0. 口径

`[事实]` 本报告覆盖的是“用 Python/TypeScript 代码描述、修改或调用电路级 SPICE 仿真”的项目，不包含纯数字 HDL、纯 PCB 布线、纯 GUI 画图和仅做数学符号推导。

`[事实]` 近期热度采用两类证据：

1. 仓库累计 stars、forks 和 open issues；
2. 默认发布分支或明确活跃分支最近 20 次提交的时间分布，以及最新 PyPI 发布时间。

`[事实]` GitHub Search API 无匿名接口的 star 增长历史，因此不声称“近 30 天新增多少 stars”。

---

## 1. 结论

`[事实]` 在直接做 SPICE 仿真的库中，**SpiceLib 是近期开发最活跃的通用方案**：146 stars，PyPI 1.6.4 发布于 2026-10-04，最近 20 次提交中 19 次落在过去 30 天。

`[事实]` **PySpice 仍是代码建模层最成熟的方案**，但默认分支最后提交为 2024-01-26，活跃开发在 `devel` 分支；最近 20 次提交集中在 2026-09-03，稳定版 PyPI 仍是 2021 年发布的 1.5。

`[事实]` **Lcapy 只适合线性电路的符号分析**，不是通用非线性 SPICE 的替代品；它近期仍有中等强度维护。

`[事实]` **ahkab、ngspyce、spyci、ngspicepy 已不适合新项目**：最后有效开发分别停在 2019、2020、2022 和 2016 年。

`[事实]` **circuit-synth** 是“Python 定义电路 + 内置 SPICE 分析”路线中与当前模板最接近的项目之一，但主分支自 2026-03-08 后未再更新。

`[事实]` **tscircuit 与 atopile 是代码优先 EDA，不是 SPICE 仿真库**。tscircuit 当前开发极热，但 README 主定位是 TypeScript/React 生成原理图与 PCB；atopile 虽然 stars 最高，主分支核心代码已约 7 个月未更新，近期只有文档分支活动。

`[推断]` 若目标是继续增强当前 `PySPICE + ngspice + scipy` 模板，最合理的组合仍是：

- PySpice 继续负责电路对象建模；
- SpiceLib 负责 RAW 读取和可选的仿真任务调度；
- Lcapy 仅在需要传递函数、阻抗或符号推导时补充；
- 不把 MCP 包装器或代码优先 PCB 项目当作仿真底座。

---

## 2. 直接同类：代码定义或控制 SPICE

| 仓库 | stars | forks | 最近有效提交 | 最新发布 | 许可 | 定位与近期热度 |
|---|---:|---:|---|---|---|---|
| [PySpice-org/PySpice](https://github.com/PySpice-org/PySpice) | 873 | 211 | `devel` 2026-09-03；默认 `master` 2024-01-26 | 1.5，2021-05-15 | GPL-3.0 | 器件对象建模 + ngspice/Xyce。成熟但稳定发布很慢，207 个 open issues/PRs |
| [nunobrum/spicelib](https://github.com/nunobrum/spicelib) | 146 | 35 | 2026-10-04；最近 20 次提交中 19 次在过去 30 天 | 1.6.4，2026-10-04 | GPL-3.0 | 网表编辑、仿真调度、RAW 读取、多仿真器。当前活跃度最高 |
| [nunobrum/PyLTSpice](https://github.com/nunobrum/PyLTSpice) | 298 | 74 | 2026-06-20 | 6.0.1，2026-06-19 | GPL-3.0 | LTspice 专用旧路径；同作者后续项目已扩为 SpiceLib，新项目不优先 |
| [mph-/lcapy](https://github.com/mph-/lcapy) | 305 | 54 | 2026-08-16；最近 20 次提交中 11 次在 90 天内 | 1.26，2025-09-28 | LGPL-2.1 | 线性电路符号分析、传递函数、信号处理；不是通用非线性 SPICE |
| [ahkab/ahkab](https://github.com/ahkab/ahkab) | 380 | 86 | 默认分支 2019-03-21 | 0.18，2015-07-12 | GPL-2.0 | 纯 Python SPICE 型仿真器；历史价值高，现代维护已停 |
| [ignamv/ngspyce](https://github.com/ignamv/ngspyce) | 74 | 16 | 2020-03-11 | — | GPL-2.0 | ngspice 绑定；已停更 |
| [gmagno/spyci](https://github.com/gmagno/spyci) | 54 | 11 | 2022-12-26 | 1.0.2，2020-06-03 | MIT | 只解析 SPICE RAW；能力远小于 SpiceLib RawRead |
| [ashwith/ngspicepy](https://github.com/ashwith/ngspicepy) | 15 | 4 | 2016-11-18 | — | GPL-3.0 | ngspice Python 封装；已停更 |

`[推断]` 直接同类中可以形成实际竞争关系的只有 PySpice、SpiceLib、Lcapy 和 circuit-synth。其余项目只适合作为历史实现或特定读写工具参考。

---

## 3. 代码优先设计，但带仿真能力

| 仓库 | stars | forks | 最近有效提交 | 许可 | 仿真关系与判断 |
|---|---:|---:|---|---|---|
| [circuit-synth/circuit-synth](https://github.com/circuit-synth/circuit-synth) | 288 | 34 | 2026-03-08 | MIT | README 明确提供 `circuit.simulator()`、DC/AC 分析和 SPICE CI；与当前模板思路最接近，但已约 7 个月未更新主分支 |
| [medwatt/gmid](https://github.com/medwatt/gmid) | 163 | 32 | 2026-09-22 | Apache-2.0 | gm/Id 查表、模拟电路尺寸自动化和多 corner 设计；依赖 SPICE，但不是通用建模仿真 API |

`[推断]` circuit-synth 值得读设计接口和测试组织，不适合直接作为长期底座。gmid 适合模拟 IC 设计优化专题，不替代当前模板。

---

## 4. AI/MCP 包装器

| 仓库 | stars | forks | 最近有效提交 | 许可 | 判断 |
|---|---:|---:|---|---|---|
| [Cognitohazard/ltspice-mcp](https://github.com/Cognitohazard/ltspice-mcp) | 65 | 7 | 2026-10-22；最近 20 次提交集中在 2 天内 | GPL-3.0 | 给 LLM 调 LTspice/NGspice 的 MCP；近期爆发式活跃，但项目很新，适合参考工具协议，不宜直接做核心依赖 |
| [clanker-lover/spicebridge](https://github.com/clanker-lover/spicebridge) | 41 | 9 | 2026-04-06 | GPL-3.0 | ngspice MCP；已约 6 个月无提交，热度下降 |
| [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) | 1482 | 129 | 2026-10-15 | MIT | 不是仿真引擎；它把 SPICE 仿真作为 KiCad 审查技能之一，适合 agent 工作流而非底层库 |

`[推断]` MCP 项目的 stars 和提交量会被 AI 热点放大，核心能力仍取决于下面的 ngspice/LTspice 和 RAW 读取层。评价时要看它是否独立实现仿真、网表管理和结果校验。

---

## 5. 代码优先 EDA，不是 SPICE 仿真库

| 仓库 | stars | forks | 最近有效提交 | 许可 | 与本题关系 |
|---|---:|---:|---|---|---|
| [tscircuit/tscircuit](https://github.com/tscircuit/tscircuit) | 2863 | 337 | 2026-10-22；最近 20 次提交全在 2 天内 | MIT | TypeScript/React 定义原理图和 PCB；当前开发极热，但 README 主定位不是 SPICE 仿真 |
| [atopile/atopile](https://github.com/atopile/atopile) | 4003 | 249 | `main` 2026-03-12；近期仅 `fix/readme-web-onboarding` 文档分支 | MIT | 星数最高、代码优先 PCB DSL；核心开发近期明显降温，且 README 未以 SPICE 仿真为核心 |

`[推断]` 这两个项目适合“电路即代码”的产品路线，不应与 PySpice/SpiceLib 这种仿真基础设施直接按 stars 排名。

---

## 6. 近期热度分层

| 热度 | 仓库 | 判据 |
|---|---|---|
| 极热 | tscircuit、ltspice-mcp | 最近 20 次提交几乎全部落在 30 天内 |
| 热 | SpiceLib | 最近 20 次提交中 19 次落在 30 天内，且有 1.6.4 新发布 |
| 温 | PySpice `devel`、Lcapy、gmid | 90 天内有实质提交，但 30 天内无持续更新 |
| 降温 | PyLTSpice、circuit-synth、spicebridge | 最近有效提交约 4-7 个月 |
| 基本停更 | ahkab、ngspyce、spyci、ngspicepy | 最近有效提交超过 1 年 |
| 高 stars 但核心降温 | atopile | `main` 约 7 个月无更新，近期仅文档分支 |

`[事实]` stars 是累计关注度，不等于当前开发速度。该差异在 atopile、PySpice 和 ahkab 上最明显。

---

## 7. 对 `circuit-generation-template` 的建议

1. `[建议]` 保留 PySpice 作为电路对象建模层，但固定 `PySpice==1.5`，不要假设稳定版会快速修复 RAW 兼容问题。
2. `[建议]` 优先引入固定版本的 SpiceLib `RawRead`，替代自写 ASCII RAW 解析器。
3. `[建议]` 只有出现批量扫描、Tran/Noise 或多仿真器需求时，再引入 SpiceLib `SimRunner`。
4. `[建议]` 不因 atopile/tscircuit 的 stars 高而迁移当前模板；它们解决的是代码优先 PCB/EDA，而不是 scipy 参数优化和 SPICE 结果回读。
5. `[建议]` circuit-synth 可读其仿真接口与 CI 测试设计，但因其主分支停滞，不作为依赖。
6. `[建议]` LTspice-MCP 只作为未来 Agent 化入口的参考，当前明确缺乏长期稳定性证据。

`[反对意见]` 继续围绕 PySpice 会让模板停留在 2021 年的稳定版接口上，并承担大量手工兼容补丁。若未来主要工作是通用 SPICE 批处理和 RAW 分析，而不是电路对象建模，应考虑把重心迁到 SpiceLib 的 netlist-first 工作流。

---

## 8. 证据边界

`[事实]` 本报告未逐个安装运行所有仓库，不能据此断言数值精度、Windows 兼容性或大规模电路性能。

`[事实]` “是否支持 SPICE 仿真”优先依据各仓库 README 和公开源码；未由 README 明确支持的项目不按 SPICE 仿真库分类。

`[推测]` 若要做最终选型，下一步应选 PySpice、SpiceLib、Lcapy、circuit-synth 四个项目，在同一个 BSS138 共源放大器上比较 DC 工作点、AC 增益、Tran、Windows 安装和 API 稳定性。
