---
title: LTspice circuit-generation template redesign and execution plan
doc_type: design-plan
subject: ltspice-circuit-generation-template
snapshot_date: 2026-10-25
status: revised-after-user-feedback
review_rounds_completed: 3
review_round_limit: 3
reviewed_content_sha256: 7BECDFD2181CBEE125ED7815646C811854DC04AD45C472C367585F109683A166
post_review_revision: user-feedback-2026-10-25
sources: [user-decisions, local-template-source, spicelib-upstream-source, ltspice-mcp-live-test, adi-ltspice-reference, brainstorming-skill, grilling-skill, domain-modeling-skill, gnu-gpl-faq]
tags: [eda, circuit-simulation, tool-evaluation, spice, ltspice, mcp, python, verification, ai-agent]
supersedes: docs/research/ltspice-only-circuit-template-plan-2026-10-25.md
---

# LTspice circuit-generation template redesign and execution plan

> 本文是架构级重构方案。当前只形成评估与实施计划，不修改
> `#1 circuit-generation-template`，也不提前创建新模板代码。

## 0. 结论

`[事实]` 当前 `#1` 的仿真主链路是 PySPICE/SKiDL → 自写
`circuits/spice_utils.py` → ngspice，并用 KiCad 承担原理图与 ERC。

`[事实]` SpiceLib 1.6.4 提供网表编辑、LTspice 调度、RAW 读取和
LTspice log 读取；当前 LTspice MCP 能读写设计内容、让 LTspice
生成网表、运行仿真并读取 log/RAW。MCP 没有高层“给拓扑就自动画出
正确原理图”的接口，AI 仍然要生成或复用完整的 `.asc` 内容。

`[事实]` LTspice 官方 MCP 参考明确指出：AI 自动处理 `.asc` 的坐标、
旋转、引脚和连线容易出错；`.asc` 使用 Windows-1252，不是普通 UTF-8。
值编辑和 SPICE 指令编辑相对安全，几何修改风险最高。

`[事实]` 现有 MCP 冒烟测试只证明了 headless 模式可以打开并运行临时
`.cir`、读取 1055 点 RAW 和 `.meas`。它还没有证明 GUI 附加模式、
新 `.asc` 的可视化生成、参数化 `params.inc` 或三次修复流程可用。

`[推断]` 用“LTspice MCP 初始化、SpiceLib 批量迭代、失败时 MCP
回看”的混合架构成立，但成立条件是：

1. MCP 不进入 Python/scipy 内循环；
2. `.asc` 优先复用经过验证的参考设计；没有参考时由坐标生成器计算，
   而不是默认转人工；
3. 每次初始化都同时检查“机器可读拓扑契约 + GUI 可读性”；
4. `.asc`、网表、参数和运行产物有清晰的所有权，禁止多写者并发修改；
5. 自动修复有硬上限，失败现场可以原样交给人工。

`[建议]` 重构方向成立，先做 Gate 0 的 GUI + 参数化 `.asc` 可行性验证，
通过后再创建新的 `ltspice-circuit-generation-template`。

`[最强反对意见]` 去掉 KiCad 后，复杂或没有现成参考图的新拓扑仍可能
卡在 `.asc` 几何生成上。机器网表正确不等于画面可读，视觉检查也无法
稳定地发现所有引脚方向错误。若参考模板的覆盖面不足，AI 的第一次
成功率可能低于当前 SKiDL/KiCad 路线。

`[回应]` 主路径仍是“验证过的参考设计 + 参数化修改”，因为它成本最低。
但无参考时不能直接放弃：模板要能根据 symbol pin、网格、方向和正交
布线规则计算坐标，再通过网表、截图和最多三次修复完成可视化。人工只在
三次自动修复失败后介入。

## 0.1 SpiceLib 相比当前方案的取舍

`[事实]` 当前方案用 PySPICE/SKiDL 建立电路对象和 KiCad 原理图，再通过
自写 `spice_utils.py` 启动 ngspice、拆分分析并解析 ASCII RAW。

`[事实]` SpiceLib 是 netlist-first 的仿真基础设施：它编辑网表、调用
LTspice、读取 Binary RAW 和 LTspice log，但不提供原理图编辑器，也不
建立 KiCad 那样的器件/网络对象模型。

| 维度 | 当前 PySPICE/SKiDL/KiCad/ngspice | SpiceLib + LTspice MCP |
|---|---|---|
| 电路建模 | PySPICE 器件对象 + SKiDL Part | 以 `.asc`、`.net` 和 `topology.json` 为准，无通用对象模型 |
| 可视化 | KiCad 原理图 + 独立绘图 | LTspice GUI 原生查看 `.asc`/波形 |
| 网表生成 | 自写 SKiDL → SPICE | LTspice 从 `.asc` 生成，MCP/SpiceLib 读取 |
| RAW 解析 | 自写解析，当前只覆盖 ASCII `Values:` | SpiceLib 支持 Binary RAW、复数 AC 和 step 结果 |
| 仿真调度 | 硬编码 ngspice 子进程，混合分析靠字符串拆分 | SpiceLib 直接调度 LTspice，支持独立 run 和 log |
| EDA 能力 | ERC、symbol、可能的 PCB 扩展 | 没有 ERC/PCB，只剩仿真范围 |
| 维护面 | 大量自写兼容层，稳定 API 较旧 | 上游活跃，减少自写解析，但跟踪新版本 API |
| 许可证 | PySPICE GPL-3.0，SKiDL GPL-3.0 | SpiceLib 也是 GPL-3.0 |
| 迁移风险 | 依赖旧生态，继续背 ngspice/KiCad 兼容问题 | `.asc` 几何和 MCP 生命周期是新增风险点 |

`[推断]` 对“只做仿真、调参和 LTspice 可视化”的新模板，SpiceLib 的
收益大于代价：它删掉了最脆弱、最容易随 ngspice/NumPy 版本漂移的
自写解析和子进程层，同时把可视化统一到用户最熟悉的 LTspice。

`[反对意见]` SpiceLib 不会自动消除原理图生成错误，也不提供 KiCad 的
ERC/PCB 扩展。它只解决“网表编辑、运行和结果读取”，不能证明拓扑设计
合理，更不能替代本方案里的 topology contract、视觉门禁和人工接管。

`[结论]` 去掉 KiCad 的理由不是“SpiceLib 能替代 KiCad”，而是新模板
明确放弃 ERC/PCB 交付范围，并把 LTspice GUI 作为唯一可视化面；在这个
边界内，KiCad 的增量价值不足以抵消依赖和双原理图维护成本。

## 0.2 SpiceLib GPL-3.0 的分发边界

`[事实]` SpiceLib 采用 GPL-3.0。GPL 的核心触发点通常是“分发”受覆盖
作品、修改版，或与之结合形成的作品，而不是仅在个人或组织内部使用。
Python `import spicelib` 是否构成结合作品，需要结合调用方式、分发方式
和适用法律判断，不能只凭“放在一个独立 Python 文件里”就宣布隔离。

| 场景 | 初步判断 | 处理方式 |
|---|---|---|
| 个人/公司内部原型，不对外分发模板 | 通常风险最低 | 可把 SpiceLib 作为固定版本外部依赖使用，保留许可证和来源 |
| 公开发布模板，但只声明 PyPI 依赖、不复制 SpiceLib 源码 | 有条件接受 | 不 vendor、不修改 SpiceLib；附 GPL 声明和源码链接；正式发布前做法务确认 |
| 模板复制/打包 SpiceLib wheel 或源码 | 必须按 GPL 分发 | 提供对应源码、许可证和修改记录；模板本身通常也要重新评估许可证 |
| 修改 SpiceLib 后分发 | 必须按 GPL 分发 | 修改部分和对应源码必须可用，不能当闭源扩展 |
| 闭源商业产品中嵌入并分发 SpiceLib | 高风险，默认不接受 | 需法务意见或商业许可；没有明确许可时改用可接受的替代方案 |
| 仅通过网络服务调用，不向用户分发软件 | 与 AGPL 不同 | GPL-3.0 本身通常不因纯网络使用触发源码披露，但仍需检查客户端和部署分发 |

判断顺序：

1. 模板或包含 SpiceLib 的软件是否会交给当前法律实体之外的人？
2. 交付时是让用户自行安装 SpiceLib，还是把 SpiceLib 一起打包？
3. 是否修改 SpiceLib？
4. 模板能否接受 GPL-3.0 的分发义务？

四步中如果完全没有对外分发，可以先按内部使用接受。只要出现“打包
SpiceLib”或“闭源商业分发”，就不能仅凭技术隔离回答，必须走许可证审查。

`[建议]` 当前按“个人/内部 Prototype 模板 + 外部依赖”接受。具体边界是：

- `pyproject.toml` 固定 `spicelib==1.6.4`；
- 仓库不复制 SpiceLib 源码或 wheel；
- 不修改 SpiceLib；
- 附 `THIRD_PARTY_NOTICES.md` 和 GPL-3.0 链接；
- 模板自身暂不声明为 MIT 或其他与 GPL 冲突的许可证；
- 若将来公开或商业分发，在发布前单独做许可证 ADR。

`[推断]` 换成 PySPICE 不能解决许可证问题，因为 PySPICE 同样采用
GPL-3.0。真正能接受 SpiceLib 的条件不是“代码写得隔离”，而是明确
是否分发、如何分发，以及组织是否接受 GPL 义务。

`[需要产品决策]` 唯一必须由用户回答的是分发模型：内部使用、公开
开源、闭源商业分发，还是仅内部服务。这个答案会决定 GPL 边界是否能
接受。以上是一般工程判断，不构成法律意见。

参考：[GNU GPL-3.0](https://www.gnu.org/licenses/gpl-3.0.html)、
[GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.html)。

## 1. 目标、非目标与已定约束

### 1.1 目标

- 从自然语言需求出发，完成调研、拓扑选择、单功能电路开发、LTspice
  可视化、仿真、参数优化和结果报告。
- 这是 **Prototype 模板**：优先证明功能可实现，不把量产可靠性、
  热设计、EMC、寿命、器件降额和生产一致性作为默认目标。
- LTspice 是首选且唯一的默认仿真后端，图形和波形查看以 LTspice GUI 为准。
- 需求澄清、拓扑决策、器件模型来源、网表契约、运行记录和 Lessonlearnt
  都可追溯、可复现。
- 工具面尽量小。正常 Python 运行只需要 LTspice、SpiceLib、NumPy 和 SciPy。
- 用户只负责判断“单一功能还是多个独立功能”；内部子电路如何划分由
  agent 根据调研和仿真决定。

### 1.2 非目标

- 不做 PCB layout、Gerber、BOM、采购或生产制造。
- 不保留 ngspice 双后端。
- 不建立通用多仿真器插件框架。
- 不把 KiCad/Happy KiCad 审查流程塞进本模板。
- 不让 MCP 成为 CI 或 scipy 内循环的必需运行时。
- 不把 LCSC 库存查询结果当成“已有可靠 SPICE 模型”的证明。
- 默认不做可靠性、温度 corner、老化、最坏情况或生产裕量分析；只有
  用户把它列为功能需求时才进入验收。

### 1.3 工具边界

| 类别 | 保留 | 删除或不再直接依赖 |
|---|---|---|
| 外部程序 | LTspice、LTspice MCP、Codex | KiCad、ngspice |
| Python 运行时 | `spicelib==1.6.4`、`numpy`、`scipy` | PySPICE、SKiDL、pandas、Optuna、SymPy、Schemdraw、直接调用 matplotlib |
| Python 开发 | `pytest` | 当前只有冒烟脚本、没有自动回归的测试方式 |

本文保留 run hash、lock、dependency manifest 等要求，是为了让 Prototype
结果可复现、避免拿错文件或静默失败；它们不等于对电路做可靠性分析。

`[事实]` SpiceLib 是 GPL-3.0。模板的分发方式、代码组织方式和许可证
兼容性需要作为独立 ADR 评审；本文只做技术选型，不替代许可证判断。

## 2. 总体流程

```text
用户产品需求（功能、用途、产品约束、优先级）
  -> 初步调研：已有实现、典型拓扑、参考设计和器件路线
  -> brainstorming：在调研证据上定义候选方案和成功标准
  -> grill-with-docs：只追问产品级未决项，技术选择由 agent 决策
  -> research-informed spec 草案
  -> 判断用户看到的是单一功能还是多个独立功能
  -> feature breakdown；每个 feature 再单独调研
  -> feature 内部子电路划分（agent 技术决策）
  -> 器件筛选：LCSC/JLC 候选 + 可用模型
  -> 选择参考 .asc，或由坐标生成器创建 .asc
  -> MCP 打开并生成网表
  -> topology contract 对比
  -> 不一致：AI 截图视觉检查 -> 修复 -> 最多 3 次
  -> 网表、参数绑定、可视化和一次试跑都通过
  -> INIT_PASS：冻结 topology revision
  -> SpiceLib 批量仿真与参数优化
  -> 冻结最终 params 和模型 revision
  -> DESIGN_PASS：只验证需求要求的功能结果
  -> 数值失败或优化停滞：复制现场，MCP/AI 诊断
  -> 形成 Lessonlearnt -> 回读并影响下一 feature
  -> 集成所有 feature -> SYS 功能验收
  -> 按需求参数生成波形证据和报告
```

流程图里的“MCP”是交互和诊断入口，“SpiceLib”是可重复运行的
Python 执行入口。两者不能同时修改同一个 canonical 设计。

### 2.1 进程、GUI 和文档所有权

每次修改前必须进入且只进入一个状态：

| 状态 | 写者 | 允许的目标 |
|---|---|---|
| `INIT_MCP_WRITE` | 绑定的 MCP GUI | staging `.asc` |
| `PROMOTE_CANONICAL` | 唯一的 promotion 工具 | staging → canonical revision |
| `FROZEN` | 无写者 | 只读 canonical |
| `RUN_SPICELIB` | Python 进程 | 独立 run 目录中的副本 |
| `DIAG_MCP_READ` | MCP/GUI | diagnostics 副本，只读 |
| `HUMAN_EDIT` | 用户 | 新建 human revision，不覆盖旧文件 |

`INIT_MCP_WRITE` 开始时记录：

- LTspice PID、可执行文件路径、完整版本；
- MCP 模式（GUI-attached/background）和绑定的窗口；
- 目标文档绝对路径、打开前的文件 hash 和修改时间；
- 当前打开的全部文档及它们的保存状态；
- exclusive lock 的 owner、创建时间、TTL 和恢复凭据。

操作规则：

1. MCP 必须先按 PID 绑定准确的 GUI 实例，不能按“最新窗口”猜测。
2. MCP 只写 staging 文件；通过网表、视觉和 hash 检查后才原子提升为
   canonical revision。
3. `FROZEN` 后 GUI 只用于查看；若用户手动修改，必须转入
   `HUMAN_EDIT` 并创建新 revision，不能覆盖已冻结文件。
4. SpiceLib 只读取冻结副本，在自己的 run 目录内生成 `.net/.raw/.log`；
   优化期间 MCP 不打开这些正在写入的文件。
5. lock 的 owner 进程不存在且 TTL 已过期时，先把 lock 和现场移入
   quarantine；确认无未保存内容后才允许恢复。
6. 任何实例数量或 PID 无法唯一确认的情况都 fail closed，要求人工清理，
   不自动猜测目标实例。

canonical promotion 只能由 `tools/promote_design.py` 执行：

1. 保持 `PROMOTE_CANONICAL` 独占状态；
2. 目标 `design.rNNN.asc` 必须不存在，禁止覆盖；
3. 校验 staging hash、目标目录、源/目标同一文件系统；
4. 使用同卷原子 rename/`os.replace` 完成提升；
5. 写入 `promotion-receipt.json`，记录旧 revision、新 revision、
   前后 hash、操作者、时间和 lock id；
6. 任一步失败时，旧 canonical 保持可读，删除或隔离未提交 staging。

### 2.2 工具执行者

| 动作 | 执行者 |
|---|---|
| `status/attach/open_design/get_design_content` | Codex 的 LTspice MCP 客户端 |
| `set_design_content/get_schematic_netlist/start_simulation` | Codex 的 LTspice MCP 客户端 |
| LTspice GUI 定位、截图和窗口信息 | 本机截图脚本，由 Codex 调用 |
| canonicalizer、hash、ledger、diff、run、promotion | Python CLI |

普通 Python 脚本不通过 `uv run` 直接调用 MCP。MCP 输出先落成 JSON、
网表或图片，再由 Python 读取。只有未来确实需要无人值守时，才新增一个
经过版本锁定的 MCP client adapter；v1 不增加这个工具面。

## 3. 需求理解协议

本轮重构属于 **Architectural**，不属于 bounded change。需求阶段必须
先完成设计意图和约束，不能先创建新模板或写代码。

### 3.1 决策权限

用户是产品经理和项目经理，不是电路方案选型工程师。流程必须先在
调研结果上形成技术建议，不能把所有技术分支都变成用户问卷。

| 决策类型 | 负责人 | 示例 |
|---|---|---|
| 产品功能 | 用户 | 要放大什么信号、要实现什么转换、哪些功能必须同时存在 |
| 使用场景 | 用户 | 输入来自哪里、输出接什么、预期如何使用 |
| 产品优先级 | 用户 | 先做通功能、成本优先、尺寸优先、精度优先 |
| 验收关注点 | 用户 | 要求报告哪些参数、哪些波形和结果必须出现 |
| 分发模型 | 用户 | 内部使用、公开开源、闭源商业分发 |
| 拓扑选择 | agent | 根据论文、专利、app note、参考设计选择 |
| 内部子电路划分 | agent | 偏置、输入级、增益级、反馈、保护如何分层 |
| 器件型号 | agent | 在 LCSC/JLC 候选中做功能和模型适配 |
| 具体参数值 | agent | 初始值、范围、优化目标 |
| 仿真设置 | agent | OP/AC/Tran/Noise、源、负载、探针和 `.meas` |
| 坐标与连线 | agent | 参考模板、布局规则、坐标计算和修复 |

`[规则]` 只有产品结果会发生实质变化、且调研无法给出合理默认值时，才让
用户做选择。技术实现有多个可行方案时，agent 自己比较并记录 ADR。

### 3.2 阶段顺序

1. 用户提交产品级需求，不要求先写技术规格。
2. agent 做初步调研，找已有实现、典型拓扑、参考设计和可采购器件。
3. `brainstorming` 基于调研提出 1-3 条架构路线和产品级取舍。
4. `grill-with-docs` 只追问仍未确定的产品问题；内部加载 `grilling`
   和 `domain-modeling`，同步写术语和 ADR。
5. agent 把“用户需求 + 调研证据 + 技术选择”合成为 `spec.md` 草案。
6. 用户确认功能范围和报告要求，不逐项确认器件、参数或仿真设置。

### 3.3 提问规则

1. 先调研，再追问。不能先让用户指定增益、供电、拓扑或器件，再拿这些
   预设去“验证”调研。
2. 不把可查证事实反问给用户；agent 查论文、datasheet、参考设计和
   现有项目。
3. 不询问 agent 可以自行决定的技术细节，例如 R1 初值、LTspice
   分析类型、子电路如何分块、具体器件封装。
4. `grill-with-docs` 一次汇总当前产品级 frontier 问题，给推荐答案；
   用户回答后重算，不进行无边界的技术盘问。
5. 只有产品级取舍无法从需求或调研推出时才升级给用户，例如“更小尺寸
   还是更容易采购”。
6. 术语一确定就写入 `GLOSSARY.md`；只有难以回退且存在真实取舍的决定
   才写 ADR。

### 3.4 首轮产品问题

- 这个 Prototype 要证明什么功能？一句话说明输入和输出行为。
- 这是一个功能还是多个用户可区分的独立功能？
- 使用场景、输入来源和输出负载大致是什么？
- 哪些功能必须优先跑通，哪些可以后做？
- 需求要求报告哪些参数和波形？这些是报告的必选内容。
- 是否有必须使用的连接器、电源、器件或外形约束？
- 模板是内部使用、公开开源，还是闭源商业分发？
- Prototype 的验收是“功能可复现”，还是必须贴近某个实际器件？

### 3.5 Spec 形成

`spec.md` 不是在用户第一次描述后立即冻结，而是在初步调研之后形成。
必须区分：

- `user-requirement`：用户明确要求的功能、优先级、使用场景和报告项；
- `research-derived`：由调研推导出的指标、拓扑建议、器件路线和测量方法；
- `agent-decision`：agent 自主采用的技术实现及理由；
- `assumption`：仍需仿真实证的假设；
- `non-goal`：明确不做的功能或可靠性目标。

每个 feature 的 `spec.md` 也按同样方式，在 **该 feature 单独调研之后**
形成。system spec 只定义功能边界和集成验收，不能提前替 feature
决定内部拓扑。

`REQ_GATE` 只要求用户确认功能范围和报告要求；技术选择由 agent 负责
并记录证据。进入 feature 开发前，每个 feature 还需自己的
`FEATURE_RESEARCH_GATE`。

### 3.6 需求门产物

- `requirements/product-brief.md`：用户产品输入。
- `requirements/decisions.json`：产品决策和 agent 技术决策分栏保存。
- `spec.md`：需求 + 调研 + 技术决策的合成结果。
- `report-requirements.json`：需求要求的参数、波形和结果。
- `GLOSSARY.md` 与必要 ADR。

## 4. 调研与拓扑决策

调研分两层，任何一层都不能跳过：

1. **系统级调研**：用户最初要做的 Prototype 有没有成熟实现、参考产品、
   典型架构和开源项目。
2. **Feature 级调研**：拆出每个功能 feature 后，重新查这个 feature
   是否有现成电路、参考拓扑、LTspice 示例或可复用子电路。

Feature 级调研不能复用系统级调研的结论草草代替。不同 feature 的
指标、器件和拓扑风险不同，必须单独写 `features/<id>/research.md`。

证据来源：

1. 论文、专利、教材和厂商 application note；
2. LTspice 自带参考设计；
3. ADI Signal Chain Designer、Filter Wizard、Photodiode Wizard、
   ADC Driver Tool、LTpowerCAD 导出的 `.asc`；
4. 现有项目中已经验证过的工作电路；
5. GitHub 上的现有实现和开源硬件项目；
6. LCSC/JLC 器件页面和厂商 datasheet。

`research.md` 必须写明：

- 搜索范围和关键词，避免只查到第一个方案；
- 候选实现/拓扑及其适用条件；
- 哪些设计被继承，哪些被修改，为什么；
- 指标如何测量，使用什么源、负载、分析和测量表达式；
- 参考设计的来源、许可约束和本地路径；
- 已知失效条件和不能由当前模型证明的结论。

`[规则]` 拓扑是技术决策。agent 根据调研选择并记录理由，不要求用户
指定或逐项批准。只有某个选择会改变用户看到的功能或产品取舍时，才用
产品语言向用户说明。

拓扑选择后生成 `topology.json` 和可读的 `topology.md`。电气契约通过
`TOPO_GATE` 后冻结；该门是 agent 的技术质量门。任何拓扑变化都必须
新建 revision 并更新决策记录，不允许悄悄修改。

## 5. Feature breakdown 规则

### 5.1 功能 feature 与内部子电路

用户只需要回答“这是一个功能还是多个独立功能”。agent 再决定电路
内部的 block、subcircuit 和 hierarchy。

| 层级 | 决定者 | 判断方式 |
|---|---|---|
| 产品 feature | 用户描述 + agent 整理 | 用户是否能识别出独立功能或独立使用结果 |
| 内部 circuit block | agent | 调研结果、信号流、偏置、反馈、噪声、负载和仿真可验证性 |
| LTspice subcircuit | agent | 复用、层次化和画图/网表管理需要 |

### 5.2 拆分规则

- 用户明确有多个独立功能时，拆成多个产品 feature。
- 只有一个产品功能时，不因为内部有偏置、增益、滤波或反馈就强行变成
  多个产品 feature。
- 单功能内部仍可以拆成多个 circuit block 和 `.subckt`，由 agent 基于
  调研决定。
- 某个 block 需要单独仿真时，可以建 block-level testbench，但不自动
  升级为产品 feature，也不要求用户确认。
- Feature work 可以并行，但集成前每块都必须通过自己的研究、功能验证
  和接口检查。

### 5.3 Feature 级调研门

每个 feature 在写详细 spec 前必须完成自己的 `research.md`：

- 搜索现成实现、参考拓扑和可复用子电路；
- 对至少一个主方案和一个替代方案做比较；
- 说明为什么采用当前拓扑；
- 决定内部 block/subcircuit 划分；
- 找出所需器件和可用的 LTspice/PSpice 模型；
- 定义要报告的需求参数和波形。

`FEATURE_RESEARCH_GATE` 通过后，才允许写 feature 的详细 `spec.md`、
`topology.json` 和 `.asc`。

### 5.4 Feature 产物

```text
features/F001-low-noise-preamp/
├── research.md
├── spec.md
├── topology.md
├── topology.json
├── blocks/
│   ├── bias.json
│   └── gain-stage.json
├── parts.json
├── design.asc
├── params.json
├── params.inc
├── verification.json
├── runs/
├── diagnostics/
├── lessons.md
└── report.html
```

每个 feature 先声明接口：

- 输入/输出节点和参考地；
- 源阻抗、负载、供电和偏置；
- 必须满足的 DC/AC/Tran/Noise 指标；
- 允许的模型等级和替代规则；
- stub/测试源和集成时的连接方式；
- 验收分析、探针名和 `.meas` 表达式。

拆分后保持一张 `features/graph.json` 依赖图。各 feature 独立通过后，
再开 `SYS` 集成 feature。不能把所有块画在一张未经验证的大 `.asc`
里后一次性调试。

### 5.5 两阶段放行

每个 feature 有两道不同的门：

| Gate | 证明什么 | 必须通过 |
|---|---|---|
| `INIT_PASS` | 图纸和网表正确实现拓扑，工具链能跑 | topology diff、视觉门禁、参数绑定、一次 smoke run |
| `DESIGN_PASS` | 最终参数和模型满足用户要求的功能结果 | 需求列出的指标、报告波形和 functional smoke checks |

`INIT_PASS` 只允许冻结 topology revision，不允许据此宣称设计完成。
固定顺序是：

```text
INIT_PASS
  -> 参数优化
  -> 冻结 params/model revision
  -> DESIGN_PASS（使用冻结值重跑）
  -> SYS
```

任何参数、模型、分析条件或拓扑 revision 发生变化，旧的 `DESIGN_PASS`
立即失效。只有最终冻结值上的 `DESIGN_PASS` 才能让 feature 标记完成并
进入系统集成。

`SYS` 集成门必须重新验证：

- 共享电源、偏置和地的相互作用；
- 前级输出阻抗、后级输入阻抗和负载效应；
- 各级工作点是否因连接而漂移；
- 用户要求的所有系统级功能和报告波形。

独立 feature 都通过不代表集成一定通过，集成本身也是独立 feature。

## 6. 器件选型与本地模型库

### 6.1 v1 器件来源

`[需求]` 候选器件优先从嘉立创/LCSC 有货型号中选择。

`[事实]` 库存/装配状态与 SPICE 模型可用性是两个独立维度。一个器件
能在 LCSC 买到，不代表 LTspice 有可信模型，也不代表 PSpice 模型能在
LTspice 中直接运行。

v1 的选型流程：

1. Codex 通过 LCSC/嘉立创库查询或现有 `lcsc`/`jlcpcb` 技能获取候选；
2. 缓存厂商 MPN、LCSC ID、封装、库存快照、基本/扩展库状态和 datasheet；
3. 优先筛选同时具备可用 SPICE/PSpice 模型的型号；
4. 模型来源可以是厂商 PSpice、LTspice 官方模型、厂商 SPICE 或明确标注
   的等效模型；
5. 查询发生在 Codex 设计阶段，仿真运行时不需要网络 API。

Prototype v1 只保留三种模型来源标记：

| 标记 | 用途 |
|---|---|
| `vendor` | 厂商或 LTspice 官方模型，报告默认使用 |
| `equivalent` | 等效器件模型，结果只证明功能路线 |
| `behavioral` / `ideal` | 功能验证或收敛辅助，不能宣称代表真实器件 |

### 6.2 Prototype 级模型验证

Prototype 不要求完整器件表征，只验证能正确支持所需功能仿真：

1. 模型语法能被目标 LTspice 版本解析；
2. subckt/模型名存在，端口顺序与 symbol `SpiceOrder` 一致；
3. 能在用户要求的工作条件下完成 OP 和至少一种目标分析；
4. 缺失模型、加密不兼容、pin map 错误或分析不收敛时明确 fail；
5. 报告标记模型来源，但不需要默认提交温度、老化和可靠性测试矩阵。

只有用户明确要求实际器件一致性、温度范围或可靠性时，才增加更严格的
模型资格卡。

### 6.3 本地库占位

```text
library/
├── README.md
├── pspice-inbox/       # 用户只把 PSpice 模型文件放这里
└── generated/          # 以后由模板自动生成
```

v1 不要求用户维护 `index.json`、parts 目录、symbol 目录或 qualification
结构。未来模板扫描 `pspice-inbox/` 后自行创建索引、模型元数据、symbol
映射和验证结果。v1 只保留目录和 README，不做本地库功能。

## 7. LTspice 参考设计优先

### 7.1 来源

- `%LOCALAPPDATA%\LTspice\examples\`；
- ADI 在线设计工具导出的 `.asc`；
- 本模板内人工验证并允许再分发的模板；
- 用户现有项目中已稳定的 `.asc`。

### 7.2 使用级别

| 级别 | 做法 | 自动化程度 |
|---|---|---|
| A | 直接复制已验证模板，只改 `SYMATTR Value`/TEXT 参数 | 最高 |
| B | 从参数化模板库选择同拓扑，替换器件模型和参数 | 高 |
| C | 用已验证子电路块做 hierarchy，再组合接口 | 中 |
| D | 无参考时由坐标生成器计算 symbol 位置和正交连线 | 必须实现，不能默认转人工 |

模板注册表保存来源、许可、适用分析、已验证版本、参数槽和 pin map。
不能把厂商示例的许可状态默认为“可随模板分发”；没有明确许可时，
只记录本地路径和 hash，不把文件复制进模板仓库。

### 7.3 无参考设计的坐标生成

没有现成参考 `.asc` 时，agent 必须自己计算坐标，而不是让用户手工画图。
首版采用确定性几何流程：

1. 从 `topology.json` 读取器件、网络和 signal flow。
2. 从 LTspice `.asy` 读取每个 symbol 的 pin 本地坐标、方向和
   `SpiceOrder`，不凭视觉猜测引脚位置。
3. 按 input→output 排列功能块；电源和地使用独立 rail/ground bus。
4. 初版 symbol 原点优先落在 16 单位网格，相邻器件至少留 96 单位，
   每个 pin 先引出至少 48 单位的同方向 stub。
5. 路由只允许水平/垂直线；冲突时在网格上做确定性绕线，禁止斜线。
6. `FLAG` 放在 stub 或 rail 上，不能直接压在不匹配的 pin 上。
7. `.asc` 按 Windows-1252 写入；新增值只用 ASCII，micro 写 `u`。
8. 网表生成前先跑几何预检：引脚坐标、wire 端点、短路跨线、重叠、
   sheet 边界、ground 和 text 位置。
9. MCP 生成网表并与 `topology.json` 对比，再截图做视觉检查。
10. 不一致时进入最多三次修复；三次失败后才允许人工介入。

坐标生成器不需要一次生成“漂亮”的原理图，但必须生成可读、可检查、
网表正确的图。复杂布局可以先用 block-level hierarchical `.asc`
降低单图坐标复杂度。

## 8. 拓扑契约与网表对比

### 8.1 Canonical 源和派生文件

- `spec.md`：需求事实源，只描述目标、条件和验收标准。
- `topology.json`：唯一电气契约事实源，描述应实现的器件、模型、引脚和连接。
- `design.asc`：`topology.json` 的可视化 realization，不是第二份电气事实源。
- `design.mcp.net`：MCP 触发 LTspice netlister 得到的构建产物。
- `design.spicelib.net`：SpiceLib 路径触发 LTspice netlister 得到的构建产物。
- `design.net`：通过契约检查后导出的仿真用构建产物，禁止手改。

`[事实]` MCP 与 SpiceLib 最终很可能都使用 LTspice 自带 netlister。
因此两个网表一致只能证明调用路径、文件路径和生成时刻一致，不能被
描述为“独立实现互相验证”。真正的主验证是网表与 `topology.json`
的 canonical diff。

自动修复只能改 `design.asc` 的 realization，不得修改 `topology.json`
去迎合错误网表。若判断契约本身有误，agent 必须停止当前修复循环，
重新调研并生成新的 `topology.rNNN.json` 和决策记录。若这一变化发生在
三次几何修复失败之后，则进入人工交接。旧 revision 和 hash 永久保留。

### 8.2 `topology.json` 最小结构

```json
{
  "schema_version": 1,
  "revision": "r001",
  "feature_id": "F001",
  "ports": {"in": "IN", "out": "OUT", "ground": "0"},
  "components": [
    {
      "ref": "R1",
      "template_symbol_id": "LOAD_R",
      "kind": "R",
      "pins": {"A": "IN", "B": "OUT"},
      "value": "{R1}",
      "allowed_open_pins": []
    }
  ],
  "models": [
    {
      "name": "QNPN",
      "source": "models/qnpn.lib",
      "section": "QNPN",
      "pin_order": ["C", "B", "E"],
      "hash": "sha256:..."
    }
  ],
  "dependency_policy": {"ambient_search_paths": "forbidden"},
  "analyses": ["op", "ac"],
  "probes": ["V(IN)", "V(OUT)", "I(R1)"],
  "analysis_config": {
    "temperature_c": [25],
    "options": {},
    "initial_conditions": {}
  }
}
```

实际实现要使用 typed component IR 和稳定 schema，不能用注释文本代替。
每个器件记录 named pin、netlist pin order、value/parameter、模型 section、
instance parameters 和允许悬空 pin。不能用一张“任意 JSON”绕过语义校验。

### 8.3 对比规则

1. 器件按 `ref` 匹配，同时保留模板复制前的 `template_symbol_id` 映射；
   不能只依赖可变文件名或图形中的显示文本。
2. 器件类型、模型名、模型 hash、subckt section、实例参数和引脚到网络
   映射必须匹配。
3. 电阻/电容两端允许无方向比较；晶体管、二极管、源和子电路必须按
   named pin/SpiceOrder 比较。
4. `0`、`GND` 等合法地别名规范化，但其他节点不能因大小写之外的原因合并。
5. 参数值必须匹配 `{R1}` 之类的参数绑定；数值在每次 run 中另行求值。
6. `.include`/`.lib`、inline `.model`/`.func`、模型 section 和参数文件
   必须纳入依赖清单并做内容 hash。
7. `.op/.ac/.tran` 指令不参与拓扑 hash，但必须由独立 analysis 清单校验。
8. 子电路层次先比较顶层 X 实例的引脚网络，再逐层比较子块契约。
9. 首版 `core` 白名单是 R/C/L/V/I/D/Q/M/X；`E/F/G/H/K/B` 是 `extended`，
   只有在 typed 字段和 fixture 测试完成后才能启用。任何未启用 primitive
   都 fail closed，不允许“忽略未知行后继续比较”。
10. 悬空引脚按 `allowed_open_pins` 判断；没有声明的 open pin、意外短路、
    未知模型和缺失依赖都直接 fail。
11. 多元件实例必须有显式 typed 字段；`K` 耦合、`F/H` 控制源引用和
    `B` 表达式依赖在 `extended` 启用后必须纳入拓扑 hash。

必须同时保留：

- `topology_hash`：器件、模型和连接关系的 hash；
- `parameter_hash`：参数名和绑定的 hash；
- `dependency_hash`：模型、参数、symbol、include 和 inline 定义的闭包 hash；
- `analysis_hash`：分析指令和测量项的 hash。

依赖闭包还必须包含：

- `.asy` symbol 内容和 `SpiceOrder`；
- 解析后的 include 绝对路径及其内容 hash；
- inline `.model`/`.func`，以及实际选中的 subckt section；
- `.step`、`.options`、`.temp`、`.ic`、`.nodeset`、`.save` 和压缩设置；
- LTspice `.ini`、默认库、器件默认设置、用户搜索路径和库版本；
- LTspice 可执行文件和版本。

上述内容统一写入一个 `dependency-manifest.json`。`run-manifest.json`
只引用它的 hash，不再维护另一套 `include_hash` 定义。

如果模板无法锁定这些环境输入，run 仍可执行，但报告必须标记
`reproducibility: partial`，不能声称完全可复现。

几何坐标不进入 topology hash。坐标错误由 GUI 视觉门禁发现；网表只能
证明连通关系，不能证明画面可读。

### 8.4 首轮初始化流程

```text
选择 A/B/C/D 级参考设计
  -> 生成候选 design.asc
  -> MCP 打开候选文件
  -> MCP 生成 design.mcp.net
  -> SpiceLib 从同一文件生成 design.spicelib.net
  -> 检查两个构建产物是否一致，识别 stale file/path 问题
  -> 每个网表分别与 topology.json canonicalize
  -> 比较组件、引脚、值绑定、模型、依赖闭包和分析
  -> 生成 topology.diff.json
```

“两个网表一致”是构建一致性检查，不是独立电气验证。必须分别与
`topology.json` 一致才可通过。

如果网表不一致，禁止直接开始优化。先修复或拒绝该设计。

## 9. 视觉检查与三次自动修复上限

### 9.1 视觉门禁

每个 feature 初始化后必须保存一张或多张可检查的 LTspice GUI 截图：

- 全图 fit view；
- 输入、输出和关键器件附近细节；
- 报错时对应的局部放大图。

当前 MCP 工具面没有可直接依赖的截图接口。Gate 0 必须先验证一个本地
截图工具，不把“用户手动截图”作为自动化主路径。

每张截图同时生成 `capture-manifest.json`：

```json
{
  "pid": 1234,
  "window_handle": "0x00123456",
  "window_title": "LTspice - design.r001.asc",
  "executable": "C:/Program Files/ADI/LTspice/LTspice.exe",
  "document_path": ".../staging/design.r001.asc",
  "disk_document_sha256": "sha256:...",
  "displayed_document_sha256": "sha256:...",
  "display_dirty": false,
  "image_path": ".../screenshots/fit.png",
  "image_sha256": "sha256:...",
  "zoom_mode": "fit",
  "visible_rect": [0, 0, 1600, 900],
  "dpi_scale": 1.25,
  "captured_at": "2026-10-25T00:00:00+08:00"
}
```

截图前先做机器预检：

- 窗口 PID、HWND、标题和文档路径与 lock 一致；
- MCP 读取的当前文档内容 hash 与磁盘 hash 一致；
- 若无法读取 dirty 状态，先关闭并重新打开目标文件，再立即截图；
- 截图前后各读取一次 MCP 文档 hash，两次必须一致；
- `.asc` 中没有非正交 `WIRE`；
- 关键文字和符号不落在 sheet 外；
- 所有 wire endpoint 位于 16 单位网格，且没有明显跨器件短路线；
- fit view 没有把整张图缩到不可检查的尺寸。

AI 再使用截图检查符号方向、引脚出口、连线、地、电源、文字重叠和
明显浮空。截图与文档 hash 不一致时审核无效；无法取得截图时该 feature
标记为“未完成视觉门禁”，不能声称初始化通过。

一个 PID 可能打开多个文档，标题也可能重复，因此视觉门禁唯一绑定
`HWND + document_path + displayed_document_sha256`。任一项无法核对都 fail。

### 9.2 自动修复计数

一次“自动修复”指一个带有明确根因假设的 atomic revision，可同时修改
`.asc` 的几何、连线、器件身份、模型绑定或顶层分析结构。无关修改不能
合并在同一 attempt；同一逻辑修复也不能拆成多次写文件来规避预算。
仅修改 `params.inc` 中的数值不计数。

修复预算键固定为：

```text
budget_key = sha256(feature_id + initial_topology_decision_id + repair_cycle_id)
```

- `initial_topology_decision_id` 由 agent 的 feature 调研决策生成；
  普通 revision 编号不能生成新键。
- 同一 feature 下的改名、复制目录、重启进程和新 `init_cycle_id`
  都继续使用同一个 `repair_cycle_id`。
- 只有三次失败后的人工接管事件，或用户新增了一个产品功能（新
  feature ID），才能开启新 repair cycle，并保存触发证据。
- ledger 使用只追加的 `repair-ledger.jsonl` 和 `previous_entry_hash` 哈希链；
  普通设计修改工具不能改写历史条目。

| attempt | 含义 | 允许动作 |
|---|---|---|
| `0` | 初始候选 | 从参考模板生成/参数化，不修复 |
| `1` | 第一次自动修复 | 根据网表 diff 和视觉证据做最小修改 |
| `2` | 第二次自动修复 | 重新诊断后修改 |
| `3` | 第三次也是最后一次自动修复 | 修改、重跑网表和视觉检查 |
| `3` 后仍失败 | 人工交接 | 禁止第 4 次自动修改 |

每次修复必须写 `repair-log.json`：

```json
{
  "attempt": 1,
  "budget_key": "sha256:...",
  "previous_entry_hash": "sha256:...",
  "entry_hash": "sha256:...",
  "revision_before": "r001",
  "revision_after": "r002",
  "sha256_before": "sha256:...",
  "sha256_after": "sha256:...",
  "trigger": "netlist-mismatch",
  "evidence": ["topology.diff.json", "schematic-fit.png"],
  "root_cause_hypothesis": "Q1 gate net attached to drain",
  "changes": ["design.asc"],
  "patch_summary": "move Q1 gate wire from drain to gate pin",
  "verification": {"netlist": false, "gui_visual": true},
  "next_action": "fix-pin-mapping"
}
```

attempt 3 验证失败后立即进入 `HANDOFF`，不再发生任何自动内容修改。
`HANDOFF.md` 至少包含：

- 需求、拓扑契约和当前 `design.asc`；
- 三个网表 diff；
- 全部截图；
- LTspice log 和当前模型/include 清单；
- 三次修改的前后 hash、patch summary、已验证根因和仍未验证的假设；
- 需要人工决定的最小问题，不要求人工重做全部排查。

重新启动进程、复制 feature 目录、修改 revision 文件名或进入
`HUMAN_EDIT` 都不会清零自动修复预算。任何绕过 ledger 直接写 staging
的行为都视为流程失败。

### 9.3 视觉修复顺序

网表不一致时按以下顺序排查：

1. 网表 graph diff：优先定位短路、开路、节点合并或 pin swap；
2. GUI 截图：核对符号方向、引脚出口、地/电源和连线转折点；
3. 官方 `SCHEMATIC-REFERENCE.md`：核对坐标、rotation/mirror、pin order；
4. 修复最小几何或模型绑定；
5. 重新生成两个网表并重复 diff；
6. 每次修复后重跑视觉门禁，不能只看网表变绿。

## 10. SpiceLib 参数化和优化

### 10.1 参数所有权

- `params.json` 是参数名、单位、初值、上下界和约束的事实源。
- `params.inc` 由脚本从 `params.json` 生成，不手改。
- `.asc` 中可调值使用 `{R1}`、`{Rd}` 之类参数引用。
- `.asc` 和 `.net` 中的几何、拓扑不在优化循环中修改。
- 每次 run 使用独立目录和独立网表副本，避免 `.raw` 互相覆盖。

参数化必须验证 include 闭包。复制 `design.net` 到 run 目录时，同时复制
或可解析地引用 `params.inc`、模型库和子电路文件；任何缺失都 fail fast。

### 10.2 分析组织

- `.asc` 中只保留一个 active analysis，其他分析用注释保留或由工具生成变体。
- 每次运行从同一拓扑生成一个只含单一分析指令的 `circuit.net`。
- `.op` 先通过，再运行 `.ac`、`.tran` 或其他分析。
- `.meas` 按 analysis 单独生成，禁止把 AC `.meas` 放到 Tran 中。
- 读取 RAW 前检查信号名；信号名不匹配不能被解释为“没有结果”。

### 10.3 运行记录

每个 `runs/<run-id>/manifest.json` 记录：

- feature、代码版本、模板来源和 git commit；
- `topology_hash`、`parameter_hash`、`dependency_hash`、`analysis_hash`；
- `dependency-manifest.json` 的路径和 hash；不再另设 include 闭包字段；
- LTspice 版本、SpiceLib 版本和运行命令；
- 参数 revision、模型 revision、分析类型和超时；
- 返回码、stdout/stderr、log 路径和 RAW 路径；
- 指标、目标函数、约束违规和是否通过。

`dependency-manifest.json` 是唯一依赖闭包 schema，包含 symbol、include、
inline 定义、`.step`、`.ini`、默认库、搜索路径和仿真设置。

### 10.4 优化器与停止条件

首版优先使用 SciPy 已存在的优化能力，不引入 Optuna。参数少时可用
有界 `differential_evolution` 做粗搜索，再用局部方法收尾；具体算法在
Gate 0 实测后固定为 ADR，不在第一版同时支持多种策略。

以下情况视为“优化不收敛”或“需要诊断”：

- LTspice 非零退出、无 RAW/log、模型缺失或网表语法错误：立即停止；
- 连续 3 个候选参数仿真失败：复制 run，暂停优化器；
- 目标函数连续若干轮无实质改善：默认 8 轮，可配置；
- 参数持续贴边且所有约束无法同时满足：标记为拓扑/规格矛盾；
- 目标值依赖异常大的数值或理想器件才通过：标记为 suspect result；
- `.meas` 缺失、信号名漂移或 RAW 点数异常：视为测量失败，不当作差值。

Python 只负责暂停、保存现场和返回状态，不在优化循环内调用 MCP。

### 10.5 需求驱动报告

报告不是“把所有能算的指标都列出来”，而是只回答用户要求的内容。

`report-requirements.json` 在需求阶段生成，每条至少包含：

```json
{
  "id": "RQ-001",
  "description": "1 kHz 正弦输入时的电压增益",
  "analysis": "ac",
  "probe": "V(OUT)",
  "metric": "gain_db_at_1k",
  "unit": "dB",
  "pass_condition": ">= 20",
  "waveform_required": true,
  "waveform_window": {"mode": "specified", "freq_hz": [10, 100000]}
}
```

报告规则：

1. 报告章节按 `RQ-xxx` 组织，不按“工作点、功耗、可靠性”等模板自动堆砌。
2. 每条需求必须有数值结果、pass/fail 和对应分析条件。
3. `waveform_required=true` 时必须嵌入根据当前 RAW 生成的波形图，不能
   用历史图、其它 run 的图或只有测量文字代替。
4. 波形必须标出当前参数、分析类型、横纵轴、单位、探针名和需求阈值。
5. 必须能从波形回溯到 `run-id`、RAW 文件、`.meas` 结果和拓扑 revision。
6. 未在 `report-requirements.json` 中要求的指标不进入主报告。
7. 缺少任一必选波形时报告 fail，不能标记 Prototype 完成。

波形图由 `RawRead` 读取当前 RAW 后直接生成 SVG/PNG，不依赖新增图表库。
LTspice GUI 截图用于原理图视觉检查，不替代需求参数的数值波形证据。

## 11. 诊断交接

### 11.1 诊断包

失败时将完整现场复制到：

```text
diagnostics/<feature>/<timestamp>/
├── HANDOFF.md
├── failure.json
├── circuit.net
├── params.json
├── params.inc
├── models/
├── spice.log
├── topology.diff.json
├── design.asc
├── screenshots/
└── attempted-repairs.json
```

### 11.2 MCP/AI 诊断责任

AI 只打开诊断副本，不直接修改 canonical 文件。诊断顺序：

1. 读取失败分类和完整 log；
2. 检查网表 diff、参数边界、include 闭包和模型 pin map；
3. 必要时在 GUI 打开诊断副本并检查截图；
4. 用最小实验验证根因；
5. 输出 `repair-proposal.md`，说明要改什么、为什么、风险和验证方式；
6. 不改变用户功能的技术修复由主 agent 决策并记录；产品功能变化才需要
   用户确认。三次修复失败后的人工接管是流程控制，不要求用户指定技术方案。

以下情况必须人工介入：

- 自动修复已达 3 次；
- 需要改变用户可见功能或外部产品接口；
- 规格与物理约束矛盾；
- 视觉门禁无法执行；
- 同一根因在修复后重复出现两次；
- 器件许可证、模型分发或供应链限制不明确。

## 12. Lessonlearnt 闭环

### 12.1 目录与格式

```text
lessons/
├── index.md
├── template/
│   └── LL-20261025-001.md
└── project/
    └── LL-20261025-002.md
```

每条 Lessonlearnt 使用 YAML frontmatter：

```yaml
---
id: LL-20261025-001
scope: template
phase: schematic-netlist
status: candidate
confidence: medium
applies_when:
  - ltspice-asc
  - mosfet-pin-map
tags: [ltspice, netlist, pin-order]
evidence:
  - features/F001/repair-log.json
created_at: 2026-10-25
last_validated: 2026-10-25
---
```

正文固定包含：

- 症状；
- 可复核证据；
- 根因；
- 最小修复；
- 验证方法；
- 不适用条件；
- 对下一次生成的具体检查项。

### 12.2 生命周期

| 状态 | 进入条件 | 使用方式 |
|---|---|---|
| `candidate` | 一次失败或修复中被观察到 | 作为提示，不覆盖官方文档 |
| `active` | 至少两次独立验证 | 默认注入对应阶段 checklist |
| `deprecated` | 被新证据推翻或 LTspice 版本失效 | 保留历史，不参与默认检索 |

每次 feature 初始化前，从 `lessons/index.md` 按 `applies_when`、tags、
器件类型和 LTspice 版本读取 lessons。baseline 阶段允许注入 `candidate`，
但必须带 `UNVERIFIED_LESSON` 警告，不能覆盖官方文档、拓扑契约或用户的
明确要求。`active` lesson 才作为默认 checklist。

每次 feature 结束或第三次修复失败后必须写一条复盘。

### 12.3 第一成功率度量

不要只用“感觉变好了”判断经验有效。模板要记录：

- feature 初始化后首次网表是否匹配；
- 首次 GUI 是否可读；
- 首次 LTspice 是否仿真成功；
- 达成可运行设计所需的修复次数；
- 同类拓扑后续 feature 的首次匹配率。

前 5 个 feature 作为 baseline，之后比较相同标签的初始化结果。
“独立复现”指不同 feature/revision，或清除实现后重放仍能得到同样根因和
修复效果；同一文件连续重跑不算独立证据。

只有存在对照记录且至少两次独立复现的 lesson 才能标为 `active`。
Phase 5 的验收目标是证明：

- 新产生的 `candidate` 能被第二个 feature 检索并应用；
- 应用前后有可比较的首次网表/视觉/仿真结果；
- 不要求首次验收就攒够 `active` 所需的独立证据。

## 13. 建议目录

```text
ltspice-circuit-generation-template/
├── AGENTS.md
├── README.md
├── GLOSSARY.md
├── pyproject.toml
├── requirements/
│   ├── product-brief.md
│   ├── decisions.json
│   ├── report-requirements.json
│   └── system-spec.md
├── docs/
│   ├── adr/
│   └── workflow/
├── features/
│   ├── graph.json
│   └── F001-example/
│       ├── research.md
│       ├── spec.md
│       ├── topology.md
│       ├── topology.json
│       ├── blocks/
│       ├── parts.json
│       ├── design.asc
│       ├── params.json
│       ├── params.inc
│       ├── verification.json
│       ├── runs/
│       ├── diagnostics/
│       ├── lessons.md
│       ├── evidence/
│       │   ├── waveforms/
│       │   └── measurements/
│       └── report.html
├── library/
│   ├── README.md
│   ├── pspice-inbox/
│   └── generated/
├── schematic_templates/
│   ├── registry.json
│   └── validated/
├── sim/
│   ├── ltspice_adapter.py
│   ├── topology_contract.py
│   ├── netlist_diff.py
│   ├── coordinate_generator.py
│   ├── run_manager.py
│   ├── evaluate.py
│   ├── optimize.py
│   ├── diagnostics.py
│   ├── waveform_svg.py
│   └── report.py
├── lessons/
│   ├── index.md
│   ├── template/
│   └── project/
├── tools/
│   ├── check_env.py
│   ├── check_topology.py
│   ├── capture_schematic.py
│   └── replay_run.py
└── tests/
    ├── test_topology_contract.py
    ├── test_netlist_diff.py
    ├── test_ltspice_adapter.py
    ├── test_parameterization.py
    ├── test_coordinate_generator.py
    ├── test_repair_budget.py
    ├── test_diagnostics.py
    ├── test_report_evidence.py
    └── test_lessons.py
```

不是所有示例都应预先存在。v1 只保留一个真实 RC 或 BSS138 范例，
其余能力由测试和 Gate 0 证明后再扩展。

## 14. 分阶段 Gate

### Gate 0：可独立执行的可行性 spike

Gate 0 是 throwaway spike，不创建正式模板，也不要求完整
`topology_contract.py` 或 `capture_schematic.py` 已经实现。允许在
`scratch/gate0/` 下写最小脚本和 fixture；通过后再把被证明的做法移植
到模板。

环境前置：

1. 用 Python 3.12 建立隔离环境，不依赖当前全局 Python；
2. 安装并打印 `spicelib==1.6.4`、NumPy、SciPy、LTspice 完整版本；
3. 启动一个用户可见、路径确定的 LTspice GUI；
4. 用 MCP `status`/attach 绑定该 GUI 的 PID；
5. 记录所有打开的文档、PID、路径、版本和文件 hash；
6. 若已有 headless 实例造成歧义，先隔离它们，不在多个实例间猜测。

Gate 0 由 Codex 编排：MCP 动作由 Codex 调用并记录，Python 只处理
落盘产物。每个 spike 使用自己的 fixture，不读取其它 spike 的中间产物。
G0-D/F 需要 G0-A 证明 GUI 可绑定，这是唯一的能力前置；B/C/E/G
不依赖 A/D/F。

```powershell
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0a_record_env.py
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0b_contract.py
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0c_params.py
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0d_capture.py
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0e_repair_budget.py
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0f_coordinates.py
uv run --python 3.12 --with spicelib==1.6.4 python scratch\gate0\g0g_report.py
```

#### G0-A：MCP 与 GUI 所有权

Codex MCP 动作：`status`、按 PID `attach`、列出打开文档。Python 脚本只
记录环境并在 MCP 只读操作前后计算文件 hash。

产物：

- `g0a-env.json`：Python、SpiceLib、LTspice、MCP 模式和 PID；
- `g0a-documents.json`：目标窗口、文档绝对路径和打开前 hash；
- `g0a-no-write.sha256`：只读操作前后文件 hash。

通过条件：

- MCP 明确处于 GUI-attached 模式；
- 绑定 PID 与用户在屏幕上看到的 LTspice 一致；
- 只读操作不改变文档 hash；
- 多实例或错误 PID 能被检测并拒绝。

停止条件：无法按 PID 绑定，或 MCP 状态仍为 background。

#### G0-B：`.asc` → 网表 → topology contract

该 spike 自带 `g0b-fixture.asc` 和错误副本，不读取 G0-D/E 的文件。
Codex MCP 负责打开 fixture 并导出 `g0b-mcp.net`；Python 只调用
SpiceLib 生成 `g0b-spicelib.net` 并完成 canonical diff。

产物：

- 一个已验证 RC 参考 `.asc` 的副本；
- `g0b-topology.json`；
- `g0b-mcp.net`、`g0b-spicelib.net` 和 `g0b-diff.json`；
- `g0b-src.sha256`。

步骤：

1. 不改几何，只复制参考设计；
2. 分别通过 MCP 和 SpiceLib 生成网表；
3. 用最小 canonicalizer 解析 R/C/V 和 named node；
4. 两个网表分别与契约比较；
5. 人为把一条 wire 接到错误节点，确认 diff 能指出具体器件和网络。

通过条件：

- 正常副本与契约一致；
- 错误副本 fail，并指出具体短路/开路；
- stale 或路径错误的网表不会被误判为当前文件。

说明：MCP 和 SpiceLib 很可能都调用 LTspice netlister，两者一致只证明
构建产物一致，不证明独立电气正确性。

停止条件：无法区分正常/错误网表，或 canonicalizer 对未知语法静默放过。

#### G0-C：Windows-1252 与参数化 include

该 spike 自带 `g0c-base.asc`，不依赖 MCP GUI 或其它 spike 的网表。

产物：

- `g0c-base.asc` 和 `g0c-params.inc`；
- `g0c-roundtrip.asc` 及 `g0c-encoding.json`；
- 两组不同 R/C 参数下的 OP/AC 或 Tran 结果；
- `g0c-dependency-manifest.json`。

要求：

- `.asc` 按原编码读取，新增内容只用 ASCII，`u` 不写 `µ`；
- 可调值使用 `{R1}`/`{C1}`，参数从 `.inc` 注入；
- 编辑后除目标字段外，原字节保持不变；
- 缺少 `params.inc` 时测试必须 fail；
- run 目录包含参数和模型闭包，不依赖当前工作目录的偶然文件。

通过条件：两组参数产生预期的不同仿真结果，且 manifest 能重放。

停止条件：编码 round-trip 改变原字符、参数未生效或 include 路径不稳定。

#### G0-D：GUI 截图与视觉门禁

该 spike 自带独立 `g0d-fixture.asc`，不读取 `g0c-roundtrip.asc`。
Codex 先通过 MCP 打开文件并两次读取当前内容 hash；Python 只根据
指定 HWND 截图并生成 manifest。

产物：

- fit view 和至少一张局部截图；
- 与截图对应的 `capture-manifest.json`；
- `g0d-preflight.json` 和 `g0d-visual-review.md`；
- PNG 的 SHA256。

要求：

- 截图工具能定位指定 PID 和文档窗口；
- 截图内容不是遮挡窗口、空白页或错误文档；
- manifest 能证明截图对应 `g0d-fixture.asc` 的 disk/displayed hash；
- AI 能根据截图明确描述器件方向、地、电源和关键连线；
- 人为遮挡或缩小画面时审核必须 fail。

停止条件：无法稳定取证，或截图与文档无法绑定。

#### G0-E：三次修复硬上限

该 spike 自带 `g0e-bad.asc`、最小 diff 结果和截图替身，不依赖真实
MCP/网表/视觉能力。它只证明 ledger 和 budget 机制无法被重启、改名、
复制或新 revision 绕过；真实三修缮集成在 Phase 3 验证。

产物：

- `g0e-attempt-0.json` 到 `g0e-attempt-3.json`；
- `g0e-repair-log.json`、`g0e-HANDOFF.md`；
- 每一步的前后文件 hash；
- 一个证明 attempt 3 失败后没有新写入的 hash 快照。

流程：

1. attempt 0 使用一个故意错接的副本；
2. attempt 1-3 分别执行一个 atomic patch，并调用固定替身 verifier；
3. attempt 3 保持失败；
4. 工具进入 HANDOFF；
5. 尝试重启、重命名目录、复制 feature 和触发第 4 次修改；
6. 这些操作都必须命中同一个 `budget_key` 并被拒绝，同时记录拒绝原因。

通过条件：

- 正好三次自动修复，不多不少；
- 每次都有 revision、hash、假设、diff 和验证；
- attempt 3 后 staging/canonical 设计文件 hash 不再改变；
- HANDOFF、ledger 和拒绝日志允许写入，但不进入设计文件 hash；
- HANDOFF 足以让人定位到具体 pin/net，不要求从零排查。

#### G0-F：无参考 `.asc` 坐标生成

该 spike 自带 `g0f-topology.json`，不从任何现成 `.asc` 复制几何。
它以 R/C/V 和至少一个三端器件验证 pin 坐标计算、rotation、正交连线和
ground bus。

产物：

- `g0f-generated.asc`；
- `g0f-geometry-preflight.json`；
- `g0f-mcp.net`、`g0f-diff.json`；
- fit view 截图和 `capture-manifest.json`；
- `g0f-attempts.json`。

通过条件：

- 坐标由 `.asy` pin 和 rotation 规则计算，不能人工填写；
- 所有 pin 和 wire endpoint 在 16 单位网格；
- 无斜线、无跨器件短路线、无未声明 open pin；
- 网表与 `g0f-topology.json` 一致；
- GUI 截图可读，输入/输出/地/电源可辨认；
- 人为注入两个几何错误时，系统能在三次尝试内自动修复。

停止条件：只能靠人工手改坐标、网表无法收敛到契约，或截图不可读。

#### G0-G：需求驱动报告与波形证据

该 spike 自带一个固定 RAW fixture 和 `g0g-report-requirements.json`，
不依赖其它 spike。需求中包含一个 AC 指标和一个 Tran 指标，两者都要求
波形证据。

产物：

- `g0g-report.html`；
- 每项需求对应的 `evidence/waveforms/<RQ-id>.svg`；
- `evidence/measurements/<RQ-id>.json`；
- `g0g-report-validation.json`。

通过条件：

- 报告只显示需求要求的两个结果，不出现无关指标块；
- 两项结果都有当前 RAW 生成的波形、数值、阈值和 pass/fail；
- 每张波形可回溯到 fixture RAW、probe、analysis 和参数；
- 删除任意一张必选波形后，报告验证必须 fail；
- 波形渲染不新增第三方图表库。

停止条件：只能显示标量结果、无法生成必选波形，或报告包含无法回溯的数据。

Gate 0 只有在 G0-A 到 G0-G 全部有产物、通过条件和停止条件都可复核时
才算通过。任一项失败都暂停模板创建并修订方案。

### Phase 1：新模板骨架

- 创建独立目录，不触碰 `#1`。
- 固定 SpiceLib/LTspice/Python 版本。
- 在任何发布动作前完成许可证 ADR：SpiceLib、LTspice 自身、
  厂商示例、symbol 和第三方模型各自能否分发。
- 实现 `check_env.py`、run 目录、哈希和 manifest。
- 建立单一 LTspice adapter，不建立多后端协议。
- 建立 LCSC/嘉立创查询入口和缓存，不实现本地器件库。
- 创建 `library/pspice-inbox/` 占位和自动扫描接口说明。

### Phase 2：规格与 feature 工作流

- 实现需求/术语/ADR 模板。
- 实现 feature graph 和单 feature 契约。
- 强制每个 feature 先生成独立 `research.md`，再生成 `spec.md`。
- 实现 topology contract、canonicalizer 和 diff。
- 实现参考设计 registry。

### Phase 3：LTspice 初始化与视觉修复

- 实现 A/B/C/D 模板选择。
- 实现 D 级坐标生成器、几何预检和三次修复。
- MCP 生成网表与 `topology.json` 对比。
- 截图证据、repair log 和三次上限。
- 人工交接包。

### Phase 4：SpiceLib 优化与诊断

- OP/AC/Tran 的分析变体。
- 参数化 include 闭包。
- RawRead、LTSpiceLogReader、指标和 run manifest。
- 按 `report-requirements.json` 生成逐项波形和结果。
- 优化停滞/数值失败触发诊断。

### Phase 5：真实工程验收

用用户选定的真实电路完整跑一次：

- 需求澄清和 feature 拆分；
- 系统级调研与每个 feature 的独立调研；
- agent 技术决策与拓扑确认；
- LCSC 选型和模型资格；
- 参考 `.asc` 初始化，并至少验证一次无参考坐标生成；
- 网表对比和 GUI 视觉检查；
- 一次优化；
- 冻结最终参数并在冻结值上完成 `DESIGN_PASS`；
- 一次失败诊断；
- Lessonlearnt 回读并完成第二个小 feature；
- 按需求参数生成包含波形证据的最终报告。

只有该次运行完成后，才更新 `TEMPLATES.md`，把 `#1` 标记为 obsolete，
并把新模板提升为推荐。

## 15. 验收条件

### 15.1 功能

- 单功能项目不需要 feature breakdown；多功能项目能自动生成 feature graph。
- 每个 feature 的 `research.md` 必须先于 `spec.md`，不能复用系统级调研代替。
- 用户只判断功能数量，内部 block/subcircuit 由 agent 调研后划分。
- 每个 feature 有独立 research、spec、topology、参数、run 和验收记录。
- 同一拓扑能通过 MCP 和 SpiceLib 两条路径生成可比较网表。
- 网表与拓扑契约一致时，GUI 仍需完成视觉门禁。
- 没有参考 `.asc` 时能计算坐标并生成可读原理图，不默认转人工。
- 自动修复超过 3 次立即停止，并生成可复现的诊断包。
- 优化不收敛时，Python 能保留现场而不静默吞错。
- Lessonlearnt 能在下一次 feature 初始化前被检索并应用。
- 报告只包含用户要求的参数，且每条要求都有当前 RAW 的波形证据。

### 15.2 复现性

- 每次 run 有 manifest、四个 hash、软件版本、symbol 和依赖闭包。
- 相同输入在相同 LTspice 版本下能重放。
- include 闭包缺失时拒绝运行，不产生“看似成功”的结果。
- `.asc`、`.net` 和 `.raw` 不会跨 run 覆盖。
- manifest 记录 symbol `SpiceOrder`、解析后 include 路径、inline 定义、
  `.options/.temp/.ic/.nodeset`、搜索路径和波形压缩设置。

### 15.3 可视化

- 每个 feature 至少有一张可检查的 LTspice GUI 截图。
- 截图能显示关键器件、输入输出、地和地线/电源连接。
- 视觉检查结果写入 `verification.json`，不能只写“已检查”。

### 15.4 非回归与范围

- 新模板不 import PySPICE、SKiDL、KiCad、ngspice 或 Schemdraw。
- 开发测试覆盖空值、缺失模型、坏网表、错误 pin map、超时、非收敛、
  参数越界、修复次数耗尽、坐标冲突和必选波形缺失。
- `#1` 在新模板完整验收前保持原状且未被链接为推荐替代。

### 15.5 测试分层

| 层 | 可自动运行 | 覆盖 |
|---|---|---|
| Unit/contract CI | 是，无需 LTspice GUI | canonicalizer、typed IR、repair budget、lesson parser、hash、路径 |
| Windows batch integration | 是，需 LTspice CLI | `.asc` netlist、参数 include、OP/AC/Tran、RAW/log、超时杀进程 |
| GUI acceptance | 人工或专用 Windows runner | PID 绑定、截图、视觉门禁、用户可见 GUI |

必须覆盖的边界：

- 路径含空格、非 ASCII 和长路径；
- CRLF/LF、Windows-1252 与 `µ` 字节；
- stale lock、进程退出、GUI 关闭、多个 LTspice 实例；
- staging 提升冲突、目标已存在、跨卷、拒绝 dirty GUI 截图；
- restart/rename/copy/human revision 后 repair budget 仍连续；
- 模型缺失、加密模型、pin order 错误；
- 同一 basename 下 `.raw`/log 覆盖；
- LTspice 更新后 symbol/version 改变；
- attempt 3 后 staging/canonical 设计文件写入必须失败；
- 无参考拓扑生成失败三次后进入人工交接；
- 报告中删除任一必选波形时验证 fail。

CI 不要求每个提交打开 GUI，但没有 Windows batch integration 的提交
不能宣称 LTspice 主链路可用。

## 16. 主要风险与缓解

| 风险 | 类型 | 缓解 |
|---|---|---|
| AI 画 `.asc` 几何错误 | 已知高概率 | 参考设计优先；无参考时由 pin-aware 坐标生成器、几何预检和三次门禁处理 |
| 网表正确但画面不可读 | 机器网表检查不可见 | GUI 截图、布局规则、单独视觉门禁 |
| MCP headless 无法可视化 | 环境已验证为当前状态 | Gate 0 强制 GUI-attached，不通过不建模板 |
| SpiceLib 多 include/路径解析差异 | 工具风险 | run 目录自包含、include 闭包 hash、Gate 0 实测 |
| LCSC 型号没有可用模型 | 供应链/模型风险 | 优先筛选有模型的型号，标记 vendor/equivalent/behavioral |
| PSpice 模型在 LTspice 不兼容 | 兼容性风险 | Prototype 级解析、pin order 和目标分析 smoke test |
| SpiceLib GPL-3.0 | 许可证风险 | 默认仅内部使用；外部依赖不 vendor；分发前按 §0.2 做 ADR |
| LTspice 自身、示例和第三方模型不可自由再分发 | 许可证风险 | 不把 LTspice、未授权示例或受限模型提交仓库；Phase 1 前完成 ADR |
| 优化器把模型伪影当成真实最优 | 数值风险 | 参数边界、物理 sanity checks、模型等级提示 |
| Lesson 过拟合单一失败 | 知识风险 | candidate/active/deprecated 生命周期和独立复现 |
| MCP 与 Python 同时写文件 | 数据竞争 | single-writer lock；优化期间 MCP 只读诊断副本 |
| 报告只给标量、没有原始波形 | 验收风险 | `report-requirements.json` 逐项要求当前 RAW 生成的波形 |
| 用户在调研前被技术问卷淹没 | 流程风险 | 先调研，技术决策归 agent，只升级产品取舍 |

## 17. 进入实施前仍需用户确认的决定

只保留产品级决定：

1. **分发模型**：内部使用、公开开源、闭源商业分发、仅内部服务。
   这决定 SpiceLib GPL-3.0 是否可直接接受。默认建议内部使用。
2. **首个真实 Prototype 功能**：用户只需描述想验证的功能。若暂时没有，
   agent 默认先用 RC 验证工具链，再用 BSS138 共源放大器做真实器件验证。

其他事项均由 agent 决定：拓扑、内部子电路、器件型号、参数、分析类型、
坐标、报告布局和本地库结构。

## 18. 对抗式审查记录

### Round 1

结论：无 P0；9 个 P1、3 个 P2、1 个 P3。审查认为不能按原文进入 Gate 0。

已采纳并修订：

| Review finding | 修订 |
|---|---|
| Gate 0 依赖后续模块，不可独立执行 | 当时拆成 G0-A 到 G0-E 五个 spike，定义命令、产物、通过和停止条件 |
| `topology.json`/`.asc`/`.net` 多事实源 | 明确 `topology.json` 是唯一电气契约，`.asc` 是 realization，`.net` 是构建产物 |
| 双网表被误称为独立验证 | 改称构建一致性检查，主验证改为分别对 `topology.json` 做 canonical diff |
| MCP/GUI/SpiceLib 进程所有权不清 | 增加状态表和 PID、hash、exclusive lock、staging、过期恢复规则 |
| 截图门禁不可取证 | 增加 `capture-manifest.json`、窗口/文档/image hash、机器预检和失败条件 |
| 依赖闭包缺少 symbol/配置 | 增加 `.asy` SpiceOrder、搜索路径、inline 定义、options/temp/ic/nodeset 等 |
| canonicalizer 语义不足 | 增加 typed IR、控制源/耦合/表达式/实例参数和 fail-closed 规则 |
| 三次修复计数和审计不清 | 固定 attempt 0-3；atomic patch；attempt 3 失败立即停止；记录前后 hash/revision |
| “能运行”被当作设计通过 | 增加 `INIT_PASS` 与 `DESIGN_PASS`，并把 `SYS` 集成列为独立验证 |
| LCSC/PSpice 资格标准模糊 | 增加模型资格卡和 pin-order、目标条件、反例、收敛、物理 plausibility 测试 |
| 需求技能重复调用 | 改为 `brainstorming -> grill-with-docs`，包装器内部加载 grilling/domain-modeling |
| Lesson 首次验收无法闭环 | baseline 允许带警告注入 candidate，active 改到两次独立复现之后 |
| Windows/CI 测试矩阵不足 | 增加 unit、Windows batch integration、GUI acceptance 三层和边界清单 |
| 许可证边界不完整 | Phase 1 前加入 LTspice、示例、symbol、第三方模型和 SpiceLib 的 ADR |

Round 2 将复核这些修订是否引入新矛盾。

### Round 2

结论：无 P0；5 个 P1、3 个 P2、1 个 P3。第 1 轮中 13 条已全部得到
实质或计划层处理，但 Gate 0 和技术执行链仍有缺口。

已采纳并修订：

| Review finding | 修订 |
|---|---|
| 普通 Python 命令被错误用于调用 MCP | 增加工具执行者表；MCP 由 Codex 调用并落盘，Python 只做校验和运行 |
| G0-A..E 仍互相依赖 | 每个 spike 使用独立 fixture；G0-D 只保留 GUI 能力前置；G0-E 使用替身 verifier |
| `DESIGN_PASS` 放在优化前会失效 | 固定为 `INIT_PASS -> 优化 -> 冻结参数 -> DESIGN_PASS -> SYS` |
| 修复预算可通过新 revision/进程重启绕过 | 绑定 `feature_id + topology_hash + approval_nonce`，增加哈希链 ledger 和重启/改名/复制测试 |
| 截图 disk hash 无法证明 GUI 显示内容 | manifest 增加 HWND、displayed/disk hash、dirty；截图前后通过 MCP 读取当前内容 |
| canonical promotion 执行者不明 | 增加 `PROMOTE_CANONICAL`、唯一 promotion 工具、原子 rename 和 receipt |
| dependency/run manifest 仍有两套闭包 | 统一为唯一 `dependency-manifest.json`，补充 `.step/.ini/default lib` 等 |
| primitive 白名单和 typed 规则冲突 | 拆成 core/extended 支持矩阵，未启用 primitive fail closed |
| “任何写入必须失败”与 HANDOFF 冲突 | 限定为 staging/canonical 设计文件，允许 ledger 和诊断包写入 |

Round 3 将只做最终复核，确认是否仍有 P0/P1。

### Round 3

结论：无 P0、无 P1，也没有会阻塞用户批准或导致错误结论的 P2/P3。

审查确认：

- Codex 调用 MCP、Python 处理落盘产物的分工可执行；
- G0-B/C/D/E 使用独立 fixture，G0-D 只依赖 G0-A 的 GUI 绑定能力；
- repair budget 在重启、改名、复制和新 revision 后仍连续；
- 截图通过 HWND、disk hash、displayed hash 和 dirty 状态绑定；
- `INIT_PASS -> 优化 -> 冻结最终值 -> DESIGN_PASS -> SYS` 顺序自洽；
- promotion、dependency manifest 和 core/extended topology IR 在计划层完整。

当时状态：`ready-for-user-review`；下一步建议批准 G0-A..G0-E 的
throwaway feasibility spike。该建议不包含创建正式模板、修改 `#1` 或
宣称 LTspice 主链路已经验证通过。后续用户反馈又把范围扩展到 G0-G。

### Post-review revision

用户在 Round 3 后追加了产品与流程要求。该变更没有再次启动 subagent
review，因为原要求的 3 轮上限已经用完；以下内容由主 agent 自检后写入：

- 每个 feature 在 spec 前必须单独调研现成实现和拓扑；
- 用户只做产品/项目决策，技术选择由 agent 基于调研决定；
- 模板定位改为功能 Prototype，可靠性、corner、老化和降额不是默认范围；
- 单功能不等于单一子电路，内部 block/subcircuit 由 agent 划分；
- spec 在“用户需求 + 初步调研”之后形成，不再先冻结技术指标；
- 本地库只保留 `pspice-inbox/`，其余结构由模板以后自动生成；
- 无参考 `.asc` 时由坐标生成器计算，不默认转人工；
- 报告按需求逐项输出当前 RAW 的波形和结果；
- v1 先跑通 LCSC/嘉立创器件选择，本地库只留占位；
- 增加 SpiceLib GPL-3.0 分发边界和默认内部使用建议；
- Gate 0 从 A-E 扩展到 G0-F 坐标生成和 G0-G 波形报告。

当前状态是 `revised-after-user-feedback`，等待用户确认后才可以进入
Gate 0。

