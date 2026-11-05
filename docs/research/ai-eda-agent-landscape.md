---
title: “AI 做硬件/PCB”同类项目调研报告（以 copperhead 为基准）
doc_type: research
subject: ai-eda-agent-landscape
snapshot_date: 2026-10-16
archived_date: 2026-10-17
sources: [github-search-api, github-repo-metadata, upstream-readme]
tags: [kicad, eda, ai-agent, tool-evaluation, mcp, altium, easyeda, autorouter]
---

> 快照式调研：星数、issue 数、许可证、最近推送时间均为 `snapshot_date` 当天取值，会随后变化；未逐个安装实测，能力描述取自各方自述。

# "AI 做硬件/PCB"同类项目调研报告（以 copperhead 为基准）

- 调研日期：2026-10-16（Asia/Shanghai）
- 基准对象：`copperheadhq/copperhead`（581 stars，Apache-2.0，TypeScript）
- 检索方式：GitHub Search API（14 组关键词）+ 各仓库 `/repos` 元数据 + README 一手阅读
- 关键词：kicad mcp / pcb ai agent / schematic llm / eda agent llm / circuit ai design / tscircuit / pcb autorouter ai / pcb benchmark agent / easyeda ai agent / altium ai copilot / circuit-synth / text to pcb / kicad claude skill / pcb mcp server

---

## 0. 结论

`[事实]` 同类项目非常多，且分四条互相竞争的技术路线。copperhead 的 581 stars 在这个赛道属于**中位**：头部是 atopile（3993）、tscircuit（2840）、KiCAD-MCP-Server（2757）、kicad-happy（1416）、Konnect（1086）。

`[事实]` 现有项目里，**没有任何一个拥有和 copperhead 相同的组合**："spec 门禁（提案不通过就不能编辑）+ ERC/DRC 门禁（不过就回滚）+ 文档漂移检查"。最接近该主张的两个项目星数极低（coppermind 1 star、kicad-agent-toolkit 0 star）。

`[事实]` 但"能不能真的画/改板子"这件事上，竞争者的**实证反而比 copperhead 强**：kicad-agent-toolkit 声称把一块 6 层、约 370 器件 / 1700 pad 的混合信号板用 agent 做到了 DRC-clean 出图；EasyEDA-Agent 已经在嘉立创官方插件市场上架。copperhead 的作者则自述端到端验收"从未被观察到通过"。

`[推断]` 结论：copperhead 不是"最成熟的"，而是"主张最工程化、证据最薄"的那一个。若你要的是此刻能干活的工具，头部项目更值；若你要的是"AI 改板必须可验证、可回滚"这套方法，copperhead 的设计是目前最完整的一份公开参考实现。

`[推测]` 这条赛道在未来 6–12 个月会继续洗牌：多个项目创建后数周即停更（详见 §4）。要升级成判断，需要看它们的月度提交与 issue 关闭率，本报告只采了单点快照。

---

## 1. 四条技术路线（判断"同类"的正确姿势）

同样是"AI + PCB"，做法差异极大，混为一谈会选错：

| 路线 | 谁当大脑 | 典型仓库 | 与 copperhead 的关系 |
|---|---|---|---|
| A. MCP 工具服务器 | 宿主 agent（Claude/Cursor/Codex） | KiCAD-MCP-Server、Konnect、kicad-mcp、eda-agent(Altium)、jlcmcp | 直接竞品：工具粒度更细，但没有门禁与回滚 |
| B. 编码 agent 技能包 | 宿主 agent + skills | kicad-happy、pcba-design-skills、skidl-skills、easyeda-agent | 直接竞品：生态位相同（装进 agent），偏审查或偏操作 |
| C. 代码优先 HDL | 人写代码，工具保证一致性 | atopile、tscircuit、circuit-synth | 换赛道：不靠 LLM，用"电路即代码"解决同一批问题 |
| D. 端到端"agent 画板 + 自验证" | 自带 loop 的工具 | **copperhead**、coppermind、kicad-agent-toolkit、fragua | copperhead 的真正同类，但都极早期 |

`[推断]` copperhead 落在 D 路线，而 D 路线目前是整个赛道里最不成熟的一格 —— 这也解释了它为什么只能拿到中位星数：它承诺得最多，证明得最少。

---

## 2. 对比表（2026-10-16 快照）

| 仓库 | stars | 语言 | 许可 | 最近推送 | 路线 | 写真实设计文件 | 验证门禁 |
|---|---|---|---|---|---|---|---|
| atopile/atopile | 3993 | Python | MIT | 2026-10-14 | C | 代码→KiCad | 编译期约束/规则 |
| tscircuit/tscircuit | 2840 | TypeScript | MIT | 2026-10-16 | C | 代码→PCB | 类型+测试+DRC 工具链 |
| mixelpixx/KiCAD-MCP-Server | 2757 | Python | MIT | 2026-10-01 | A | 是 | 无（宿主自行判断） |
| aklofas/kicad-happy | 1416 | Python | MIT | 2026-10-15 | B | 否（只读审查） | 审查规则（是） |
| mixelpixx/Konnect | 1086 | Rust | **AGPL-3.0**（商业授权另售） | 2026-10-12 | A | 是 | 有 design-review 审计，非强制门禁 |
| zhoushoujianwork/easyeda-agent | 685 | Go | 非标准（Other） | 2026-10-16 | B | 是（EasyEDA Pro） | 写入前后校验身份/网络/几何/DRC |
| **copperheadhq/copperhead** | **581** | TypeScript | Apache-2.0 | 2026-10-16 | D | 是（KiCad） | **强制：spec + ERC/DRC + 漂移** |
| lamaalrajih/kicad-mcp | 527 | Python | MIT | 2025-10-17 | A | 是 | 无 |
| LeoKemp223/NextBoard | 388 | Python | 无许可 | 2026-05-05 | B | 否（只出方案/BOM） | 5 道方案门控 |
| circuit-synth/circuit-synth | 285 | Python | MIT | 2026-03-08 | C | Python→KiCad | 测试/版本控制 |
| hyl64/jlcmcp | 254 | TypeScript | MIT | 2026-08-15 | A | 是（嘉立创） | DRC 自修复 |
| salitronic/eda-agent | 252 | Python | Apache-2.0 | 2026-10-15 | A | 是（Altium 实时会话） | 无（作者自述实验性） |
| biosshot/easyeda-copilot | 177 | TypeScript | MIT | 2026-10-15 | B | 是 | 部分 |
| Seeed-Studio/kicad-mcp-server | 154 | Python | 无许可 | 2026-09-28 | A | 是 | 分析为主 |
| assalas/pcb-designer-ai-agent | 135 | Python | 非标准 | 2026-10-03 | D | 是 | ML 优化，无门禁 |
| oaslananka/kicad-mcp-pro | 131 | Python | MIT | 2026-10-16 | A | 是 | ERC/DRC/DFM 工具 |
| Shaurya-Sethi/circuitron | 128 | Python | MIT | 2026-06-06 | D | 是 | 按流程 |
| tscircuit-autorouter | 90 | TypeScript | MIT | 2026-10-16 | 专用 | — | 布线算法 |
| Keitark/pcba-design-skills | 33 | Python | MIT | 2026-09-22 | B | 部分 | 有 |
| ForestHubAI/boardsmith | 36 | Python | AGPL-3.0 | 2026-03-11（当日即停） | D | 是 | 无 |
| kidandcat/fragua | 6 | Go | MIT | 2026-10-04 | D | 自制格式 | 有 |
| nexatech-ltd/kicad-agent-toolkit | 0 | Python | — | — | D | 是 | **有（超出 ERC/DRC 的检查）** |
| charlesmmorais/coppermind | 1 | Python | MIT | — | D | 是 | **有（事务 + 验证门禁）** |
| EDA-bench/eda-bench | 4 | — | — | — | 评测 | — | 35 个 KiCad 重建任务 |

---

## 3. 值得单独说的几个

### 3.1 mixelpixx 系（KiCAD-MCP-Server → Konnect）：赛道事实标准

`[事实]` `KiCAD-MCP-Server`（2757 stars，MIT）注册 244 个工具，含原理图 65 个、Freerouting 集成、JLCPCB 250 万器件目录。README 顶部直接指向继任者 **Konnect**：同名作者用 Rust 基于 KiCad 官方 IPC API 重写、以 KiCad 10 原生插件形式分发、228 个工具、beta 状态、**AGPL-3.0 且另售商业授权**。

`[事实]` Konnect 有 223 个 open issue，密度远高于 copperhead。

`[推断]` 这是"工具数量"路线的代表：把能力面铺到极宽，把是否安全交给宿主 agent。它和 copperhead 是**路线之争**，不是功能强弱之争 —— copperhead 主动限制工具（MCP 只暴露 5 个粗粒度工具），Konnect 主动扩张工具。

`[事实]` 许可证是硬约束：AGPL-3.0 对商业闭源集成不友好，需要买商业授权。

### 3.2 aklofas/kicad-happy（1416 stars）：你已经装了

`[事实]` 它就在你本机的 kicad-happy 插件里。定位是 **KI 只读设计审查**：解析原理图/PCB/Gerber、追网表、算电压、查 datasheet 交叉引用，支持 Claude Code / Codex / Copilot CLI / Antigravity / opencode，也能作为 GitHub Action 跑 PR 审查。MIT、CI 绿灯、仅 3 个 open issue、最近推送 2026-10-15。

`[推断]` 在你现有栈里，kicad-happy 覆盖"看和判断"，copperhead 覆盖"改和门禁"，二者互补。若只想装一个，kicad-happy 的成熟度与维护状态明显更好。

### 3.3 zhoushoujianwork/easyeda-agent（685 stars）：中文生态里最接近 copperhead 的

`[事实]` 面向**嘉立创 EDA 专业版**，在立创插件市场上架；通过官方 `eda.*` API 操作，写入前后校验器件身份、引脚网络、几何、DRC 和保存状态；覆盖"PDF/尺寸图建库 → 需求到整板 → 布局布线 → 丝印 → DRC → 制造检查"。Go 实现，GitHub 识别许可为 Other（非标准，商用需自查）。

`[推断]` 它的"写前写后都验证"与 copperhead 的验证门禁同源，但平台不同（EasyEDA Pro vs KiCad）、形态不同（插件/CLI/技能 vs CLI/MCP）。`[推测]` 如果你的团队用立创生态，它的落地阻力小于 copperhead；要升级为结论，需要实测它在一块真实板上的成功率。

### 3.4 nexatech-ltd/kicad-agent-toolkit（0 stars）：主张最像 copperhead，且有最强实证声明

`[事实]` 自述："让 agent 把 KiCad 10 板子从原理图带到制造输出，**且不信任 agent 自己的结论**"；含 Freerouting 多轮布线、板↔原理图同步、以及一组超出 ERC/DRC 的验证（去耦路径长度、无网络引脚、真实铜箔 IR drop、上电时序、射频参考连续性、同型号 IC 的支撑件不对称、器件耐压 vs 电源轨）；所有编辑工具默认只打印计划、加 `--apply` 才落盘。README 声称这套工具源自一块 **6 层、约 370 器件 / 1700 pad** 的混合信号板的实际推进，"被 agent 带到了 DRC-clean 的制造发布"。

`[推断]` 这与 copperhead 的 `--dry-run`、ERC/DRC 门禁、rollback 是同一个设计哲学的不同实现，且验证清单更深（触及电气行为，不只是连通性）。0 star 说明它还没被社区发现，不说明它没价值。

### 3.5 charlesmmorais/coppermind（1 star）：同一主张的另一种写法

`[事实]` 自述为"语义化、事务化、带验证的 KiCad MCP 服务器"：agent 描述电路而非坐标，工具解析真实符号、构造 Circuit IR、生成原理图、跑 ERC、审阅版面组织，**只有通过安全门禁才确认变更**；MIT、KiCad 10/11、Python 3.11+。

`[推断]` 与 copperhead 的差异在"语义层"：copperhead 让 agent 编辑 s-expression 文本但加了门禁，coppermind 试图让 agent 根本不用碰坐标。后者理论上更稳，前者理论上更通用。

### 3.6 代码优先路线（没有 LLM 也能成立）

`[事实]` **atopile**（3993 stars，MIT，活跃）用语言描述电路 + 编译期验证；**tscircuit**（2840 stars，MIT，活跃）用 TypeScript/React 生成原理图与 PCB，另有 MIT 授权的 `tscircuit-autorouter`；**circuit-synth**（285 stars，MIT）用 Python 定义电路并配合 Claude Code，但已 7 个月未推送；**faebryk** 已并入 atopile（其仓库 README 第一行写明 "faebryk has merged with atopile"）。

`[推断]` 这条路线的价值主张与 copperhead 正交：它用确定性语言消灭"AI 幻觉式改板"，代价是人要学 DSL。copperhead 的 ROADMAP 也承认这条路 —— Phase 4 明确写"从 tscircuit / atopile 导入而不是对抗"。

### 3.7 评测基准开始出现

`[事实]` `EDA-bench`（Harbor 数据集，35 个自包含 KiCad 重建任务，含聚合指标）；另有 `pcba-bench`（"agent 能否从简报做出可制造的 PCBA"）、`hwe-bench`（LLM agent 修真实硬件 bug）。copperhead 的 ROADMAP 也把 `copperbench` 列为独立仓库。

`[推断]` 这是赛道从"做 demo"走向"比分"的信号，对采购决策有用：有基准后，"agent 到底能不能做出可制造的板"会从自述变成可比较的数字。目前这些基准星数都在个位数，还不能用作决策依据。

---

## 4. 活跃度与可信度信号（快照法）

`[事实]` 停更/极早期：`lamaalrajih/kicad-mcp`（527 stars）最近推送 2025-10-17，约一年未更新；`circuit-synth` 7 个月；`NextBoard` 5 个月且 0 issue；`boardsmith`、`PCBai` 建仓当日即停；`kicad-mcp`、`fragua`、`coppermind`、`kicad-agent-toolkit` 等小项目在 2026 年 2–7 月密集出现。

`[事实]` 头部项目同样有单点依赖：Konnect / KiCAD-MCP-Server 同一作者，copperhead 约 76% 提交来自 1 人，coppermind / kicad-agent-toolkit 均为极小团队。

`[推断]` 高 star + 高 open issue（Konnect 1086/223）与高 star + 低 issue（kicad-happy 1416/3）反映两种截然不同的维护风格：前者能力面宽、回归多；后者范围窄、趋于稳定。选型时"issue 少"未必是没人用，也可能是范围克制。

`[事实]` 许可证风险集中在一处：Konnect 与 boardsmith 是 AGPL-3.0，easyda-agent/assalas 等为 GitHub 无法识别的自定义许可，商业化前必须逐份读。

---

## 5. 结论：copperhead 的坐标

`[事实]` 它有的：KiCad 原生、两条强制门禁、git 快照回滚、文档漂移检查、确定性绘图引擎、MCP 5 工具面、MIT 系许可（Apache-2.0）。

`[事实]` 它没有的：端到端通过的公开证据、跨平台 CI、多维护者、可比的基准成绩、已被社区验证的出图质量。

`[推断]` 因此它的差异化是**方法论的完整性**，而不是能力的完备性。同一主张更极端的实现（kicad-agent-toolkit 的电气检查清单）与更语义化的实现（coppermind）已经出现，说明这个"门禁派"细分正在形成，copperhead 是其中文档最讲究、star 最多、证据最弱的一个。

`[最强反对意见]` 若目标只是"让 agent 帮我画/改板子"，copperhead 现在不是最优解：它的核心循环未证明，而 Konnect/EasyEDA-Agent 已经把"能操作真实工程"做成了上架或可用的产品；把时间投在 copperhead 上，等于用你的时间去替它完成 Phase 1 验收。

---

## 6. 给你的建议

`[建议]` 按目的分支，而不是按 star 排序：

1. **只想让 Codex 看懂并审查 KiCad** → 用已有的 kicad-happy（只读、成熟、低风险）。已经装了，零成本。
2. **要 AI 真的动手改板、且能接受早期工具** → 优先试 Konnect 或 EasyEDA-Agent（按你实际用的 EDA 平台选），但先确认许可（AGPL/自定义）。
3. **要"AI 改板必须可验证、能回滚"** → copperhead 的设计值得抄，工具值得等：先只用它 LLM-free 的 `init` / `check` / `export bom`。
4. **要长期可复现、不在意写代码** → atopile / tscircuit 是唯一已经被大规模使用验证的路线。

`[不同意 1 的场合]` 上面第 1 条假设你只要"看"，如果你要的是"审查 + 写入前门禁"的组合，那 kicad-happy 不够，必须引入 A 或 D 路线。

`[反对意见]` 现在就把任何一条固化成模板库里的长期模板，都是为流动性最高的东西做长期承诺：这个赛道 1 岁的大项目一只手数得过来，多个仓库建仓数周即停更，跨平台支持普遍缺失。若要落库，建议做成**选型表 + 技能载荷（类似现有 `#7`）**，而不是钉死某一个实现。

---

## 7. 本次未核查（诚实边界）

- 未逐个安装/实测这些项目，能力描述来自其 README 与元数据，未验证宣称的真伪（尤其 Konnect 的 228 工具、kicad-agent-toolkit 的 6 层板成果、EDA-bench 的 35 个任务）。
- 未审计任何项目的代码质量、安全性（MCP 工具面的提示注入与数据外流）、或 issue 中的真实缺陷分布。
- star/issue/推送时间是单点快照，未做趋势分析。
- 未覆盖私有/闭源商业产品（JITX、Flux、Celus、Quilter 等），它们不在此次"GitHub 仓库"检索范围内。
- 未检索中文平台（Gitee、立创社区、知乎/微信）上的同类项目，可能漏掉只在中文生态发布的项目。
