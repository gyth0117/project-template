# 模板工程索引

> **用途**：回答"我要做某事，有没有现成模板"时，先读本文件定位模板，
> 再只读命中模板的 `README.md` 获取工程细节。
> **不要**为了找模板去遍历各模板内部源码——索引 + 命中的 README 足够。

---

## 1. 模板清单

| # | 模板目录 | 类型 | 一句话能力 | 技术栈 | 入口文档 |
|---|---|---|---|---|---|
| 1 | `circuit-generation-template/` | 领域脚手架 | 电路**自动生成 → SPICE 仿真 → 参数优化 → 可视化报告**全流程 | Python 3.12 / uv / PySPICE / SKiDL / ngspice / KiCad / scipy / optuna / schemdraw | `circuit-generation-template/README.md` |
| 2 | `universal-workflow-template/` | 流程框架 | 通用**规格驱动开发工作流**（S1-S8 + P1-P5 预览 + 四级门禁 + profile 扩展），纯软件默认、硬件靠 `hw-test` profile | Markdown 工作流 + PowerShell 安装器 | `universal-workflow-template/README.md` |
| 3 | `fusion-workflow-template/` | 流程框架 | **硬件/DUT 内置版**规格驱动开发工作流（S1-S8 + 三级门禁 + 真机 DUT 验证） | Markdown 工作流 + DUT 串口脚本（Python） | `fusion-workflow-template/README.md` |
| 4 | `spec-kit-template/` | 流程框架 | **上游官方原版**规格驱动开发工具链（`specify` CLI 把 `/speckit-*` 装进项目，多 agent 集成 + extension/preset/bundle/workflow 生态） | Python 3.11+ / uv + 上游源码快照 | `spec-kit-template/README.md` |
| 5 | `sdd-workflow-template/` | 流程框架 | **上游原版三合一**（spec-kit 骨架 + superpowers 纪律 + CE 复利）：router 显式调度、每槽位唯一 owner、**零复制**（技能全用全局插件，冲突在 UI 里逐技能关掉） | Markdown 契约 + 路由安装器（不复制技能） | `sdd-workflow-template/README.md` |
| 6 | `sdd-workflow-portable-template/` | 流程框架 | **#5 的自带技能版**：同一条 SDD 流水线，27 个技能随模板走，可在**没装 superpowers/CE 插件**的机器上直接移植 | Markdown 契约 + 自带技能副本（2.5 MB） | `sdd-workflow-portable-template/README.md` |
| 7 | `scripthub-template/` | 技能载荷 | **轻量脚本开发 + 脚本库管理**：需求澄清→检索脚本库→读 lessonlearnt→开发→review→测试→沉淀；自带**不依赖 git** 的轻量版本管理（含多脚本"脚本分支"） | 单个 `SKILL.md` + `reference/` guideline（无外部依赖） | `scripthub-template/README.md` |
| 8 | `ltspice-circuit-generation-template/` | 领域脚手架（待实跑验证） | LTspice Prototype 电路：调研→feature→坐标/参考 `.asc`→网表契约→SpiceLib 调参→需求波形报告 | Python 3.12 / uv / SpiceLib / LTspice / MCP / NumPy / SciPy | `ltspice-circuit-generation-template/README.md` |
| 9 | `sdd-workflow-portable-direct-plan-template/` | 流程框架 | **#6 的单计划版**：删掉 S7 细化，S5 的 `tasks.md` 直接写成可执行计划（`### Task N:` 块），全流程只有一份计划文档 | Markdown 契约 + 自带技能副本 + spec-kit 模板/技能覆盖 | `sdd-workflow-portable-direct-plan-template/README.md` |
| 10 | `hardware-obsidian-copilot-template/` | 知识库/Agent 工作区（安装式） | 在既有硬件项目 Vault 中增加 **`Project.md` 索引、`10_Notes/`、Copilot Skills、Git 每日维护**，不改 `00`～`09` 业务目录 | Markdown + PowerShell + GitHub Copilot instructions/skills + local Git | `hardware-obsidian-copilot-template/README.md` |
| 11 | `sdd-workflow-plugin-direct-plan-template/` | 流程框架 | **#5 的零复制单计划版**：superpowers/CE 来自全局插件，S5 的 `tasks.md` 直接作为执行计划，不产生 `exec-plan.md` | Markdown 契约 + 插件依赖 + spec-kit 项目级 tasks 覆盖 | `sdd-workflow-plugin-direct-plan-template/README.md` |

> `#1` 是**拷贝式**模板（拷走即成新工程骨架）；`#2`/`#3`/`#4`/`#5`/`#6`/`#9`/`#10`/`#11` 是**安装式**模板
> （用安装器/拷贝命令把工作流装进已有目标项目）。两类落地方式不同，别混。
> `#4` 是**上游原版**（装 `specify` CLI → `specify init` 进项目）；`#2`/`#3` 是借其骨架**自研的中文门禁改造版**。
> `#5` 是**上游原版三合一调度器**且**零复制**：与上游一模一样的技能留在全局插件（永远跟上游更新），
> 项目里只装一个 router + 阶段契约，同槽位技能在插件 UI 里逐个关掉（清单见其 `WORKFLOW.md` §3）。
> `#6` 是它的**自带技能版**（同契约、技能随模板走），用于移植到没装插件的机器；代价是副本会过期。
> `#9` 是 `#6` 的**单计划版**：删掉 S7「细化」，`tasks.md` 在 S5 直接产出执行计划（无 `exec-plan.md`）；
> 阶段号与 #5/#6 **不兼容**，同一个 feature 只选一套。
> `#11` 是 `#5` 的**零复制单计划版**：技能仍来自全局插件，但流程与 #9 对齐，`tasks.md` 直接执行；
> 项目内只覆盖 spec-kit 的 `speckit-tasks` 与 tasks 模板，不复制 superpowers/CE 技能。
> `#7` 既不是工程骨架也不是安装器，而是**技能载荷**（拷贝式）：`SKILL.md` + `reference/` 拷到目标平台
> 的技能目录即可；**不要装给 Codex**（会与 #5/#6 的技能互相命中）。
> `#8` 是 `#1` 的候选替代脚手架，目前处于**用户实跑验证期**；验证通过前不把 `#1` 标记为 obsolete。
> `#10` 是**安装式知识工作区模板**：向已有硬件项目根目录追加 `Project.md`、
> `10_Notes/`、Copilot instructions/skills、Markdown-only Git 规则和每日维护脚本，
> 不创建或重排 `00`～`09`；适合 Obsidian Vault 与 GitHub Copilot workspace 使用同一项目根目录。
>
> 其余工作区（`03_Auto_Sign_In`、`05_PCBADevelopment`）目前**尚未**入库；
> `04_MIC_App` 是 `#3` 的真实落地案例（不是模板）。

---

## 2. 按需求定位（先看这张表）

| 你的需求关键词 | 命中模板 | 备注 |
|---|---|---|
| 电路、电路设计、放大器、滤波器、振荡器、比较器、稳压电源、电荷泵、DC-DC、偏置电路 | #1 | 含"先调研后设计"硬性前置流程 |
| SPICE、ngspice、PySPICE、网表、netlist、DC 工作点、AC 频响、Bode、瞬态仿真 | #1 | 子进程模式已内置兼容性 patch |
| SKiDL、KiCad 原理图、`kicad_sch`、ERC、元件库 symbol | #1 | SKiDL → KiCad 10 联动 |
| 参数优化、调参、自动优化、scipy、Nelder-Mead、optuna、指标达标 | #1 | 含单步试参 + 收敛过程可视化 |
| 电路需求整理、设计指标、spec 文档 | #1 | `tools/collect_spec.py` 对话式采集 |
| 仿真报告、原理图标注、节点电压图、调参报告 | #1 | 输出单文件 HTML 报告 |
| LTspice、SpiceLib、LTspice MCP、Prototype、功能优先、需求波形证据、PSpice 本地库占位 | #8 | 待实跑验证；不会做 PCB/BOM/可靠性默认分析 |
| 规格驱动开发、需求→spec→plan→tasks→实现→验证、新功能/新项目的完整流程 | #2 / #3 / #4 / #5 | 四者都覆盖，默认 #2；选型见下 |
| 章程 constitution、门禁 gate、对抗审查、reviewer 子代理、知识沉淀 `solutions/` | #2 或 #3 | #4 是原版，无门禁协议与 `solutions/` |
| GitHub 官方 spec-kit、`specify` CLI、`specify init`、`/speckit-*` 技能 | #4 | 上游原版，装进项目即可用 |
| 多 coding agent 切换（Codex / Claude / Copilot / Cursor / Gemini…）、extension / preset / bundle / workflow 生态 | #4 | #2/#3 只面向 TRAE `.trae/skills/` 布局 |
| 避免插件技能互相抢、每槽位唯一 owner、项目里按阶段显式调度 | #5 | 同槽位技能在插件 UI 里**逐技能**关掉（12 个，见 `WORKFLOW.md` §3）；项目只装 router |
| superpowers 那套开发纪律（brainstorm / worktree / 2-5 分钟任务 / subagent 执行 / TDD / 评审 / 收尾）要原样保留 | #5 | 不改造上游文本，靠接缝覆盖（计划路径、执行模式） |
| 三合一：spec-kit 章程→任务 + superpowers 执行纪律 + CE 沉淀 | #5 | 唯一硬冲突 `speckit-implement/converge` 已列入排除清单 |
| 移植到没装插件的机器 / 换台电脑还要能用 / 不想依赖 marketplace 与插件开关 | #6 / #9 | 都是自带技能版；#9 另删掉了 S7 细化 |
| 两份计划文档重复 / 想让 `tasks.md` 直接当执行计划 / P4 一次审完执行步骤 | #9 | 从 #6 fork；`tasks.md` 用 `### Task N:` 块，S7 直接执行；需 `-SpecKit` |
| 已装 superpowers/CE 插件 / 想零复制 / 同时只要 `tasks.md` 单计划 / 接受插件技能开关 | #11 | 从 #5 fork；项目内只覆盖 spec-kit tasks 技能与模板；`writing-plans` 需关闭 |
| 写个小脚本 / 单文件工具 / 简单应用，不想走重流程 | #7 | 七步轻量流程；#5/#6 在这种 case 上太重 |
| 脚本库、有没有现成脚本、可复用比例、lessonlearnt、经验沉淀、知识沉淀 | #7 | `index.md` 检索 + `lessonlearnt.md` 两级索引 |
| 纯沙盒环境（没 git、不能装任何工具）下的脚本开发与版本管理 | #7 | 版本只用文件名/目录名表达，禁止调用 git |
| zentGUI action、automated json task 等私有协议脚本 | #7 | 严格按 `reference/` 下 guideline，禁止推测语法（当前为占位，需先填） |
| H-PREVIEW 阶段预览点、profile 扩展包、会话交接 handoff、可交互原型 | #2 | #3 无这些机制 |
| 硬件/自动化测试的真机验证（串口 DUT、sign-off、TEST-REPORT 交付件） | #3 或 #2+hw-test | #3 内置；#2 需 `-Profiles hw-test` |
| 与 `04_MIC_App` 既有工程保持一致 / 沿用原版 fusion | #3 | 该工程就是 fusion-workflow 落地 |
| 纯软件 / Web / 数据脚本 / 自动化工具的新项目（要流程治理） | #2 | 工作流只驱动流程，不写业务代码 |
| Obsidian、硬件项目 Vault、10_Notes、流水账、AI 整理笔记、项目上下文 | #10 | 只增加 AI 工作区，不重排 `00`～`09` |
| GitHub Copilot、`copilot-instructions.md`、路径级 `*.instructions.md`、`applyTo` | #10 | 使用官方仓库级与路径级指令格式 |
| 先做 Agent 笔记工作区，未来再与 PI/项目看板插件整合 | #10 | 提供低耦合文件接缝和 AI 来源规则，不依赖插件 API |
| PCB 布局布线、Gerber、贴片、生产文件 | 无 | 现模板只到原理图/网表，不含 PCB layout |
| 纯手工电路理论推导、不用仿真的作业题 | 无 | 不建议套用 #1 |
| 只是"帮我写个脚本/改一处代码"、不需要规格与门禁流程 | 无 | 套工作流是负担，直接做 |

**判断规则**：

1. 按关键词命中 #1 → 读 `circuit-generation-template/README.md`。
2. 命中 LTspice/SpiceLib/Prototype 关键词 → 优先读 `ltspice-circuit-generation-template/README.md`；需要 `#1` 的 KiCad/ngspice 能力时不要选 #8。
3. 命中 #4 → 读 `spec-kit-template/README.md`（上游原版；别与 #2/#3 混用同一 feature）。
4. 命中 #5 → 读 `sdd-workflow-template/README.md`（含阶段契约 `WORKFLOW.md`；依赖 #4 的 CLI）。
5. 命中 #6 → 读 `sdd-workflow-portable-template/README.md`（自带技能版；先确认是"要移植到没装插件的机器"）。
6. 命中 #9 → 读 `sdd-workflow-portable-direct-plan-template/README.md`（自带技能 + 单计划；先确认用户接受"P4 审执行步骤"）。
7. 命中 #11 → 读 `sdd-workflow-plugin-direct-plan-template/README.md`（零复制 + 单计划；先确认插件已启用且接受关掉 `writing-plans`）。
8. 命中 #7 → 读 `scripthub-template/README.md` + `SKILL.md`（**技能载荷**，不是项目骨架；也不要装给 Codex）。
9. 命中 #2/#3 → 先按下表选一个，再只读该模板的 `README.md`（必要时读模板内 `AGENTS.md`）。
10. 命中 #10 → 读 `hardware-obsidian-copilot-template/README.md`（安装式；追加 `Project.md`、`10_Notes/`、Copilot instructions/skills 和可选每日维护）。
11. 全部未命中 → 直接告诉用户"当前没有匹配模板"，说明最接近的选项，不要硬套。

> **落地 SDD 工作流（`#5`/`#6`/`#9`/`#11`）前先做环境检查**：看 `~/.codex/plugins/cache/` 下是否同时存在
> `openai-api-curated/superpowers/` 与 `compound-engineering-plugin/compound-engineering/`，
> 且 `~/.codex/config.toml` 里两个 `[plugins."…"]` 的 `enabled` 不为 `false`。
> **齐备 → `#5`**（零复制，技能跟上游更新）；**任一缺失 → `#6`**（自带技能，可移植）。
> `#9` 也是自带技能，环境结论与 `#6` 相同；核心区别是阶段结构（`tasks.md` 即执行计划），
> 另有 S1-S5 审查/冻结与门禁重排。
> **插件已齐备且想单计划 → `#11`**（零复制 + `tasks.md` 即执行计划）；它需要关闭
> `writing-plans`，并由 `<Target>/.agents/skills/sdd-router` 强制任务块连续到 EOF。

| 选型问题 | 选 #2 universal | 选 #3 fusion |
|---|---|---|
| 项目是纯软件 / 还没想清楚领域？ | ✅ 通用核心，零领域负担 | 会带入用不上的 DUT 内容 |
| 需要人工预览点（P1-P5）与可交互原型？ | ✅ 内置 | ❌ 无 |
| 需要 profile 机制 / 以后要加别的领域扩展？ | ✅ 唯一有 profile 的版本 | ❌ 领域写死 |
| 需要会话交接（handoff）技能？ | ✅ 有 `uw-handoff` | ❌ 无 |
| 要与 `04_MIC_App` 既有工程对齐？ | ❌ 布局与阶段编号不同 | ✅ 同源同布局 |
| 只要最少的门禁层级？ | 四级门禁 | ✅ 三级门禁，概念更少 |

> `[建议]` 新项目默认 #2；`[反对意见]` 如果你已经有一套跑顺的 fusion 工程、或团队习惯
> 接口就是三级门禁，切到 #2 会带来阶段编号与状态文件不兼容（universal 2.0 与 1.x/0.x 状态文件不兼容），
> 迁移成本可能大于收益——这种情况继续用 #3。
>
> `[建议]` 想要**上游原版**（英文流程、多 agent 集成、extension/preset/bundle 生态、跟随上游升级、
> air-gapped 离线 `init`）选 #4；`[反对意见]` #4 没有门禁协议、没有 profile/DUT 治理、也没有中文产物规范，
> 且模板内 `upstream/` 是**固定快照**——要跟上游走就得自己重新同步，或改用 `-FromPyPI` 每次取最新发布版。
> `#4` 与 `#2/#3` 的产物与状态文件互不兼容，同一个 feature 只选一套。
>
> `[建议]` 想要**一条显式的 SDD 流水线**（三套上游各管一段、每步一个 owner、技能不再互相抢）选 #5；
> 它**零复制**——技能全留在全局插件（零维护、永远跟上游更新），项目里只有 router + 契约。
> `[反对意见]` 它依赖 superpowers/CE 插件保持启用，而且"关掉同槽位技能"的状态存在
> `~/.codex/config.toml` 的 `[[skills.config]]` 里（可脚本核对，但**换机器/重装要重做**）；技能描述还受 `SkillMetadataBudget` 约束，
> 超预算会让**所有**描述被整批丢弃；另外它是英文上游原味，没有 #2/#3 的中文门禁协议。
> `#5` 与 `#2/#3` 状态文件/产物布局互不兼容，同一个 feature 只选一套。
>
> `[建议]` 只有"要拿到没装插件的机器上跑"才选 #6；否则用 #5。`[反对意见]` #6 把 27 个技能副本冻结在模板里
> （快照日 2026-10-16），上游更新不会自动进来，**副本会静默过期**——用久了可能与 #5 行为不一致；
> 且 #6 与 #5 的阶段表/产物布局**完全相同**，同一个项目混用两套安装器会互相覆盖契约。
>
> `[建议]` 如果你已经确认"`tasks.md` 就该是执行计划"（不再单独产 `exec-plan.md`），选 #9。
> `[反对意见]` P4 的评审对象从 30 KB 变成 ~70 KB；#9 的阶段号与 #5/#6 不兼容（S7 含义不同），
> `.sdd/state.yaml` 不能混用；`vendor/` 仍是 2026-10-16 快照。它目前**还没经过一次真实项目验证**。
>
> `[建议]` 如果你已经装了 superpowers / CE，又不想维护 `vendor/` 副本，同时要单计划，选 #11。
> `[反对意见]` #11 仍需执行插件单技能关停（包括 `writing-plans`），换机器/重装要重做；
> 插件升级可能改变 `task-brief` 行为，因此 `tasks.md` 必须保持任务块连续到 EOF；项目内仍有
> spec-kit `speckit-tasks` 覆盖文件，不是"一个项目文件都不装"。

---

## 3. 模板详情

### #1 circuit-generation-template

| 项 | 内容 |
|---|---|
| 定位 | 电路工程的**脚手架 + 工具链**，不是某个具体电路 |
| 适合 | 从零设计一个新电路并要仿真验证、自动调参、出报告 |
| 不适合 | PCB layout / 封装 / 生产制造；纯数字逻辑验证；无仿真的纯理论推导 |
| 模板内容 | 需求采集器、PySPICE 电路范例、SKiDL+KiCad 范例、ngspice 子进程仿真、scipy 优化模板、schemdraw 标注原理图、HTML 报告生成器、环境自检与诊断脚本 |
| 新工程改动点 | 只需改**电路拓扑**和**设计指标**；基础设施文件直接复用（见 README §2「文件分类」） |
| 强制流程 | 先调研（写 `research.md`）→ 经用户确认 → 再设计；规则见模板内 `AGENTS.md` 与 `.trae/skills/circuit-research-first/SKILL.md` |
| 机器依赖 | Python 3.12（uv 管理）、ngspice-46 `ngspice_con.exe`、KiCad 10 symbol 库；环境是否就绪先跑 `tools/check_env.py` |
| 起步命令 | `uv venv --python 3.12` → `uv sync` → `uv run python tools\check_env.py` |
| 真实案例参考 | `D:\01_lixuan\01_AI\01_CircuitGeneration\piezo_chargepump\`（源工程中的落地项目，含 `spec.md`/`spec.json` 与优化结果；仅作参考，不是模板） |
| 来源 | 迁移自 `D:\01_lixuan\01_AI\01_CircuitGeneration\project_template`（TRAE 工程），2026-10-05 部署到本模板库 |
| 部署时修复 | ① `circuits/spice_utils.py` 的 `export_spice()` 现在会自动创建输出目录（原版拷到新工程后 `circuits/_sim` 不存在会报 FileNotFoundError）；② `simulations/sim_subprocess.py` 改走 spice_utils 的 ngspice 子进程链路（原版用 PySPICE 自带解析器，读不了 ngspice-46 的 ASCII rawfile）；③ 补 `AGENTS.md` 供 Codex 使用 |

**使用模板建新工程**：

```powershell
Copy-Item -Recurse `
  D:\01_lixuan\01_AI\00_Project_Template\circuit-generation-template `
  D:\projects\my_circuit
cd D:\projects\my_circuit
uv venv --python 3.12
uv sync
uv run python tools\check_env.py
```

---

### #2 universal-workflow-template

| 项 | 内容 |
|---|---|
| 定位 | **流程框架**（不是领域脚手架）：把"需求 → 规格 → 计划 → 任务 → 实现 → 验证 → 知识回流"变成带门禁的强制流程 |
| 类型 | 安装式模板 —— 用 `install.ps1` 装进**已有目标项目**，不是拷走当新工程 |
| 适合 | 纯软件项目要流程治理；硬件/自动化测试项目要 DUT 真机验证；以后还想加别的领域扩展 |
| 不适合 | 一句话小改动、探索性脚本；已有 fusion 状态文件需要续跑的老工程 |
| 核心机制 | S1-S8 阶段 + **P1-P5 人工预览点（H-PREVIEW，continue/revise/reject）** + 四级门禁（G-ADV 对抗 / G-SIGN 共签 / G-HUM 交付件 / H-PREVIEW）+ **profile 扩展机制** + 决策分层与提问白名单 |
| 模板内容 | 10 个 `uw-*` 技能（router/brainstorm/constitution/specify/plan/tasks/implement/verify/compound/**handoff**）、7 个 subagent 定义、5 个 artifact 模板、`profiles/README.md` 机制规范、`hw-test` profile（DUT 串口驱动 + 场景化验证 + sign-off）、`install.ps1` |
| 新工程落地方式 | `.\install.ps1 -Target <项目> -Profiles none`（纯软件）/ `-Profiles hw-test`（硬件）/ 省略 `-Profiles` 装全部 profile 并由 `uw-router` 首跑询问 |
| 安装后布局 | `<Target>/.trae/skills/uw-*/`、`<Target>/.fusion/{WF.md,gates.md,agents/,templates/,profiles/,profile.yaml}`、`<Target>/specs/<###-feature>/`、`<Target>/solutions/` |
| 版本 | v2.0.0（README 版本节）；部署时工作树含未提交的 v2.0.0 重构（git HEAD 为 82b7341 = v1.1.0），**已按工作树内容部署** |
| 来源 | 迁移自 `D:\01_lixuan\01_AI\02_Automation_Test\universal-workflow`，2026-10-13 部署到本模板库 |
| 部署时补充 | ① 新增本模板 `AGENTS.md`（Codex 入口 + 部署命令 + TRAE 布局在 Codex 下的注意事项）；② 索引补选型规则 |
| 上游关系 | 由 fusion-workflow 通用化而来（1.0.0 源自 fusion v0.2.0；2.0.0 移植 fusion v0.3.0 变更集）；**与 1.x/0.x 状态文件不兼容** |

```powershell
# 复制模板到别处也一样能用，install.ps1 以自身位置为源
D:\01_lixuan\01_AI\00_Project_Template\universal-workflow-template\install.ps1 `
  -Target D:\projects\my_proj -Profiles hw-test
```

### #3 fusion-workflow-template

| 项 | 内容 |
|---|---|
| 定位 | **流程框架**（硬件/DUT 内置专用版）：同一条 S1-S8 主线，但验证层与 DUT 治理写死在核心里 |
| 类型 | 安装式模板 —— 手工拷贝到**已有目标项目**（上游未提供 `install.ps1`） |
| 适合 | 硬件 / 自动化测试项目；要与 `04_MIC_App` 既有工程保持同布局同阶段编号；只想用更少概念（三级门禁） |
| 不适合 | 纯软件项目（会带入用不上的 DUT 内容）；需要人工预览点 / profile 扩展 / handoff |
| 核心机制 | S1-S8 阶段 + **三级门禁**（G-ADV 对抗 / G-SIGN 共签 / G-HUM 交付件）+ 模块冻结与 mini-cycle + 章程冻结 + DUT 真机验证（S7 三模式：mock → unit → DUT） |
| 模板内容 | 9 个 `fw-*` 技能（router + 8 阶段）、8 个 subagent 定义（含 `dut-verify-witness`）、5 个 artifact 模板、`scripts/dut/` 串口驱动 3 个脚本 |
| 新工程落地方式 | 手工拷贝：`skills/*` → `<Target>/.trae/skills/`；`agents/ templates/ scripts/ WF.md gates.md` → `<Target>/.fusion/`（完整命令见模板内 `AGENTS.md`） |
| 安装后布局 | 同 #2，但无 `profiles/`、无 `profile.yaml`，改为 `.fusion/scripts/dut/` |
| 版本 | 标注不一致：README 写 0.1.0 / git HEAD b625301 = v0.2.0 / `fw-router` 自标 v0.3；部署时工作树含未提交重构，**已按工作树内容部署** |
| 来源 | 迁移自 `D:\01_lixuan\01_AI\02_Automation_Test\fusion-workflow`，2026-10-13 部署到本模板库 |
| 部署时修复 | 上游 README 快速开始**漏拷 `WF.md`/`gates.md`**（fw-router 必须读 `.fusion/WF.md`，否则直接路由失败）；已在部署版 README 补上，并在模板 `AGENTS.md` 给出完整命令 |
| 部署时剔除 | 源工作树里未提交的 `OPTIMIZATION-DRAFT.md`（未定稿优化草案）**未纳入**模板库 |
| 真实案例 | `D:\01_lixuan\01_AI\04_MIC_App`（`specs/001-pc-audio-analyzer` 跑完全流程，含 reviews/、dut-evidence/、test-report/，以及 `solutions/` 两条知识沉淀） |

---

### #4 spec-kit-template

| 项 | 内容 |
|---|---|
| 定位 | **上游官方原版工具链**（既不是领域脚手架，也不是自研门禁流程）：`specify` CLI 把 `/speckit-*` 技能装进目标项目 |
| 类型 | 安装式模板 —— `install.ps1` 装 CLI（源为模板内 `upstream/` 快照，可离线构建），再 `specify init` 装进**已有目标项目** |
| 适合 | 想用 GitHub 官方原版 SDD 流程；多 agent 切换；要 extension / preset / bundle / workflow 生态；要跟随上游升级 |
| 不适合 | 要中文门禁协议 / profile / DUT 治理（用 #2 或 #3）；要中文产物规范 |
| 核心机制 | `/speckit-constitution`（每项目一次）→ `specify → plan → tasks → implement → converge` 主线，按需 `clarify` / `checklist` / `analyze`；落到哪个 agent 目录由 `--integration` 决定 |
| 模板内容 | `upstream/`（spec-kit 源码快照，仅构建所需子集约 4.1 MB）+ `install.ps1` + `README.md` + `AGENTS.md` |
| 新工程落地方式 | `.\install.ps1` 装 CLI → `.\install.ps1 -Target <项目> -Integration codex` 就地初始化（或 README 里的 `uv tool install` 等价命令） |
| 安装后布局 | `<Target>/.specify/{memory,templates,scripts,workflows,integrations}` + `<Target>/.agents/skills/speckit-*/`（codex 集成实测路径） |
| 依赖 | Python 3.11+ / uv；**装 CLI 需网络，`specify init` 不需网络**（模板资产内嵌在 wheel，上游为 air-gapped 场景设计） |
| 版本 | 模板 1.0.0；内含上游 spec-kit `1.2.1.dev0`（main @ `f6e72bc`，2026-10-15） |
| 来源 | 上游 https://github.com/github/spec-kit（MIT，全文在 `upstream/LICENSE`），2026-10-16 部署到本模板库 |
| 部署时处理 | ① 剔除 `.git`/`docs`/`media`/`newsletters`/`tests`/`.github`/`design`/`examples`/`integrations`/`.devcontainer`/`.specify`（上游自身 dogfood 状态）；② 新增本模板 `README.md` + `AGENTS.md` + `install.ps1`；③ 实测 `uvx --from upstream specify init --here --integration codex` 全链路通过（`specify 1.2.1.dev0`） |

---

### #5 sdd-workflow-template

| 项 | 内容 |
|---|---|
| 定位 | **上游原版三合一调度器**：spec-kit 出骨架 · superpowers 出纪律 · CE 出复利，用一个 router 显式调度 |
| 类型 | 安装式模板（**零复制**）—— `install.ps1` 只装 `sdd-router` + `<Target>/.sdd/WORKFLOW.md` 阶段契约 + 幂等追加 `<Target>/AGENTS.md` 路由段落；**不复制任何第三方技能** |
| 适合 | 要一条显式 SDD 流水线又不想维护技能副本；要上游原版的 superpowers 纪律与 CE 沉淀；被"插件技能互相抢"困扰 |
| 不适合 | 要中文门禁协议 / profile / DUT 治理（用 #2/#3）；目标项目不是 git 仓库；不愿手动点插件开关；想把 superpowers/CE **整插件**关掉的人 |
| 核心机制 | **零复制 + 每槽位唯一 owner**：与上游一样的技能留全局插件，同槽位技能在插件 UI 里逐个关掉（12 个）；项目里只留 router + 契约。另有 P1/P2/P3/S12 人工裁决点与小改动判据（借 `ce-brainstorm` 分流思想，可跳过 S1–S7） |
| 阶段主线 | S0 分流 → S1 澄清(superpowers:brainstorming) → S2 章程 → S3 规格 → S4 计划 → S5 任务(以上 spec-kit) → S6 worktree → S7 细化(writing-plans) → S8 执行(subagent-driven-development，内含 TDD/评审/验证) → S12 收尾 → S13 沉淀(`ce-compound`) |
| 关键接缝 | ① `writing-plans` 原文允许覆盖计划路径 → 改指 `specs/…/exec-plan.md`；② `executing-plans` 原文"有 subagent 就用 subagent-driven-development"（Codex App 在列）；③ `using-git-worktrees` 原文"优先原生 worktree 工具" |
| 关停清单（插件 UI 手点） | CE 6 个：`ce-brainstorm`/`ce-plan`/`ce-work`/`ce-worktree`/`ce-commit-push-pr`/`lfg`；mattpocock 6 个：`engineering/tdd`/`engineering/code-review`/`engineering/implement`/`engineering/implement-spec`/`engineering/to-spec`/`engineering/to-tickets`。**superpowers 一个都不用关**（14 个全是 owner 或轮外工具），kicad-happy 全留 |
| 项目内移出 | `-SpecKit` 自动把 `speckit-implement`/`speckit-converge`/`speckit-taskstoissues` 移到 `<Target>/.sdd/disabled-skills/`（不在技能根下→不加载，可恢复）。前者是**唯一硬冲突**：会自驱实现并与 superpowers 执行纪律并行 |
| 模板内容 | `WORKFLOW.md`（阶段契约，唯一权威；含关停清单表与 `<!-- disable-list: ... -->` 标记）+ `skills/sdd-router/` + `install.ps1` + `README.md` + `AGENTS.md` |
| 安装后布局 | `<Target>/.agents/skills/sdd-router/`（唯一技能）、`<Target>/.sdd/WORKFLOW.md`、`<Target>/AGENTS.md`（标记 `<!-- sdd-router:begin -->`）、`<Target>/specs/`、`<Target>/solutions/`；（`-SpecKit` 时另有 `.specify/` 与 `.sdd/disabled-skills/`） |
| 依赖 | `superpowers@openai-api-curated` 与 `compound-engineering@compound-engineering-plugin` **必须保持启用**（安装器读 `~/.codex/config.toml`，发现 `enabled = false` 直接报错退出）；`-SpecKit` 需 #4 装出的 `specify` CLI；目标项目须是 git 仓库 |
| 版本 | 2.0.0（2026-10-16，零复制；1.0.0 的"复制 28 个技能"路径已废弃） |
| 部署时验证 | 实测：临时 git 仓库装出**只有 `sdd-router`** 的技能目录 + 契约 + 幂等 AGENTS 段落；`-SpecKit` 后剩 8 个无害 `speckit-*`，3 个冲突技能进 `.sdd/disabled-skills/`；用假 HOME 把插件设成 `enabled = false` 会被守卫拦下并报错 |
| 关键依据 | ① Codex 二进制 `exec-server\src\discoverV2\capability_locations.rs`：`.agents/skills` 与 `plugins/cache` 并列为能力位置；② `SkillMetadataBudget`：超预算会"整批丢弃技能描述"；③ 技能粒度开关确实存在（字段 `disabled_skill_names`，属 `RemotePluginSkillResponse`），但状态存在 app 自己的存储里（`config.toml`/`.codex-global-state.json`/`plugins/data`/`state_5.sqlite`/`codex-dev.db` 均无），故只能走 UI |
| 修正记录 | 部署中途曾判定"只能按插件粒度关"，经用户 UI 观察 + 二进制 `disabled_skill_names` 字段证实技能粒度开关存在；随后又发现该类插件**整插件关掉时详情页不列技能**（这才是当时"看不到开关"的原因）。方案相应从"复制白名单"改为"零复制" |

---

### #6 sdd-workflow-portable-template

| 项 | 内容 |
|---|---|
| 定位 | **#5 的自带技能版**：同一条 SDD 流水线（阶段表 / 接缝 / 判据 / 状态文件与 #5 完全一致），差别只在技能随模板走 |
| 类型 | 安装式模板（**自带技能**）—— `install.ps1` 把 `vendor/` 的 27 个技能 + `sdd-router` 装进 `<Target>/.agents/skills/`，并写契约 / 上游声明 / AGENTS 段落 |
| 适合 | 要移植到**没装 superpowers/CE 插件**的机器；不想依赖 marketplace 与插件开关；接受"副本会过期"的维护成本 |
| 不适合 | 想永远跟上游更新（用 #5）；要中文门禁 / profile / DUT（用 #2/#3） |
| 与 #5 的区别 | ① 技能来源：`vendor/` 副本 vs 全局插件；② 冲突处理：默认无需处理（插件不在就没冲突），只有目标机器装了插件时才按 §3.1 关；③ 上游更新：手动重拷 vs 自动 |
| 内置技能 | superpowers 13 个 + CE 14 个（**含 `ce-debug`、不含 `systematic-debugging`**）——debug 槽只留 `ce-debug`，与主机的实际选择一致 |
| 模板内容 | `WORKFLOW.md`（与 #5 同源，多一段"自带技能"说明）+ `skills/sdd-router/` + `vendor/{superpowers,compound-engineering}/{skills,LICENSE}` + `install.ps1` + `THIRD-PARTY-NOTICES.md` + `README.md` + `AGENTS.md` |
| 安装后布局 | `<Target>/.agents/skills/{27 技能,sdd-router}`、`<Target>/.sdd/{WORKFLOW.md,THIRD-PARTY-NOTICES.md}`、`<Target>/AGENTS.md`（标记 `<!-- sdd-router:begin -->`）、`<Target>/specs/`、`<Target>/solutions/`；（`-SpecKit` 时另有 `.specify/` 与 `.sdd/disabled-skills/`） |
| 依赖 | **不需要** Codex 插件；`-SpecKit` 需 #4 装出的 `specify` CLI；目标项目须是 git 仓库 |
| 体积 | 2.47 MB（27 个技能副本 + 各自 LICENSE） |
| 移植步骤 | 拷整个模板目录（含 `vendor/`）→ 先跑 #4 装 CLI → `install.ps1 -Target <项目> [-SpecKit]` |
| 部署时验证 | 实测：临时 git 仓库装出 28 个技能（27 自带 + router）；`-SpecKit` 后 35 个且 3 个冲突技能入 `.sdd/disabled-skills/`；检测到本机装了插件时自动打印关停提醒，缺失时提示"无需处理"；模板内无 `__pycache__`/`.git` 等垃圾 |
| 已知维护成本 | `WORKFLOW.md` 与 #5 是**两份副本**，改契约要两边同步；`vendor/` 技能同样会静默过期（快照日 2026-10-16） |
| 快照版本 | superpowers 插件 `6.3.0`（缓存目录 `0722921d`）、compound-engineering `3.30.5` |

---

### #9 sdd-workflow-portable-direct-plan-template

| 项 | 内容 |
|---|---|
| 定位 | **#6 的单计划版**：删掉 S7「细化」，原 S8 执行重编号为 S7；S5 的 `tasks.md` 直接写成执行计划（`### Task N:` 块），S7 直接执行 |
| 类型 | 安装式模板（**自带技能**）—— `install.ps1` 装 12 个 superpowers + 14 个 CE + `sdd-router`；**完整流程必须加 `-SpecKit`**，再覆盖 `speckit-tasks` 技能与 `.specify/templates/overrides/tasks-template.md` |
| 阶段表 | S1 澄清(审查→P1) → S2 章程(审查→P2) → S3 规格(审查→P3) → S4 技术计划(审查→冻结，无人工门禁) → S5 执行计划(审查→P4) → S6 worktree → S7 执行（内含 S8 TDD / S9 评审 / S10 验证）→ S11 收尾 → S12 沉淀 |
| 与 #6 的区别 | ① 删除 S7 细化（原 S8 执行重编号为 S7）与 `exec-plan.md`；② `tasks.md` 改为 `### Task <整数>:` + `## Global Constraints`；③ 不打包 `writing-plans`；④ `task-brief` 增加 `##` 级标题边界补丁；⑤ S1–S5 加 `ce-doc-review`（默认 persona，≤3 轮）与 `.sdd/artifacts.yaml` 冻结台账 |
| 为什么合并 | 实测项目里 `tasks.md` 与 `exec-plan.md` 是同一批 127 个 T-ID，后者只多步骤 + 三块复述（AC 表、文件树、Global Constraints）；两份必然漂移 |
| 代价 | P4 评审对象从 30 KB 变 ~70 KB；阶段号/门禁号与 #5/#6 **不兼容**（S7 含义不同，P2/P3/P4 重新分配）；审查最多 3 轮会增加时间；`vendor/` 仍会过期 |
| 机器契约 | `task-brief` 只认 `^#+\s+Task\s+<整数>`；spec-kit 旧的 `- [ ] T001` 格式会切不出任务 |
| 安装后布局 | **基础 27 个技能**（12 superpowers + 14 CE + router）；`-SpecKit` 另加 `speckit-*` owner（具体数量随 spec-kit 版本），并把 3 个硬冲突技能移入 `.sdd/disabled-skills/`。另有 `.specify/templates/overrides/tasks-template.md`、`.sdd/{WORKFLOW.md,THIRD-PARTY-NOTICES.md,artifacts.yaml,scripts/artifact-hash.ps1}`、`AGENTS.md` 路由段 |
| 验证状态 | ⏳ **待用户在新项目跑通一次后确认**；通过前不要把 #5/#6 标记为 obsolete |
| 版本 | 1.1.2（2026-11-14）：修复安装器 here-string 反引号转义导致生成的 `AGENTS.md` 含 TAB/ESC。1.1.1 修正跨文件门禁编号、S5-lite、冻结台账示例与插件检测；1.1.0 引入 S1–S5 审查循环 + 冻结台账。1.0.0 为 #6 fork 基线 |

---

### #11 sdd-workflow-plugin-direct-plan-template

| 项 | 内容 |
|---|---|
| 定位 | **#5 的零复制单计划版**：保留全局插件依赖，删掉 S7「细化」，原 S8 执行重编号为 S7；S5 的 `tasks.md` 直接作为执行计划 |
| 类型 | 安装式模板（**零复制**）—— `install.ps1` 只装 `sdd-router`、`.sdd/` 契约与冻结工具；`-SpecKit` 后覆盖 spec-kit 项目级 `speckit-tasks` 与 tasks 模板，并把 3 个 `speckit-*` 硬冲突技能移入 `.sdd/disabled-skills/` |
| 适合 | 已安装并启用 superpowers / compound-engineering；想跟上游更新；不想维护 2.5 MB `vendor/`；只要 `tasks.md` 单计划 |
| 不适合 | 没装插件（用 #6/#9）；不愿在插件 UI 里逐技能关闭冲突项；不能接受 `writing-plans` 全局关闭 |
| 阶段表 | S1 澄清(审查→P1) → S2 章程(审查→P2) → S3 规格(审查→P3) → S4 技术计划(审查→冻结，无人工门禁) → S5 执行计划(审查→P4) → S6 worktree → S7 执行（内含 S8 TDD / S9 评审 / S10 验证）→ S11 收尾 → S12 沉淀 |
| 与 #5 的区别 | ① 删除 S7 细化；② `tasks.md` 改为可执行 `### Task N:` 块；③ 禁用 `writing-plans`；④ S1–S5 增加 `ce-doc-review` 审查、P1–P4 与冻结台账；⑤ 项目内覆盖 spec-kit tasks 技能与模板 |
| 与 #9 的区别 | 行为与 #9 对齐，但技能来自全局插件，不打包 `vendor/`；`task-brief` 不修改，因此要求 `tasks.md` 所有 `##` 段前置、任务块连续到 EOF |
| 模板内容 | `WORKFLOW.md`、`skills/sdd-router/`、`skills/speckit-tasks/`、`templates/tasks-template.md`、`scripts/artifact-hash.ps1`、`install.ps1`、`THIRD-PARTY-NOTICES.md`、`README.md`、`AGENTS.md` |
| 安装后布局 | `.agents/skills/sdd-router/`、spec-kit 项目级 `.agents/skills/speckit-tasks/SKILL.md` 覆盖、`.specify/templates/overrides/tasks-template.md`、`.sdd/{WORKFLOW.md,THIRD-PARTY-NOTICES.md,artifacts.yaml,scripts/artifact-hash.ps1}`、`.sdd/disabled-skills/`、`AGENTS.md` 路由段 |
| 依赖 | 两个全局插件必须已安装并启用；`specify` CLI；git；`ce-doc-review`；完整流程必须 `-SpecKit` |
| 机器契约 | `task-brief` 只读 `#+ Task <整数>`；所有 `##` 必须在任务前，`### Task 1:` 之后不得再出现 `##`，任务块连续到 EOF |
| 验证状态 | ⏳ **待实跑验证**；通过前不要把 #5 标记为 obsolete |
| 版本 | 1.0.0（2026-11-26）：从 #5 fork；单计划 + S1–S5 审查/冻结 + 零复制 |

---

### #10 hardware-obsidian-copilot-template

| 项 | 内容 |
|---|---|
| 定位 | 硬件项目 Obsidian Vault 的**轻量 AI 工作区**，同时提供 GitHub Copilot 仓库级和路径级指令 |
| 类型 | 安装式模板：对已有硬件项目根目录运行 `install.ps1` |
| 适合 | 整个项目文件夹就是 Obsidian Vault；同一目录作为 GitHub Copilot workspace；已有 `00_imformation`～`09_Certification`；想先独立运行 Agent 工作流 |
| 不适合 | 想重排业务目录；需要插件安装器；需要完整硬件资料解析；项目根目录不是 Obsidian Vault |
| 核心机制 | `Project.md` 项目索引 + `10_Notes/` 分层 + Copilot 仓库级/路径级规则 + 4 个项目 Skills（含地道英文基础直译）+ Markdown-only Git + 每日 24 小时维护任务 |
| 模板内容 | `README.md`、`install.ps1`、`payload/Project.md`、`payload/10_Notes/`（含 maintenance/tools）、3 个 Markdown 模板、`.github/copilot-instructions.md`、2 个路径级 `*.instructions.md`、4 个 `.github/skills/*/SKILL.md` |
| 安装后布局 | `<Target>/Project.md`、`<Target>/10_Notes/`、`<Target>/.github/copilot-instructions.md` 管理段、`<Target>/.github/instructions/*.instructions.md`、`<Target>/.github/skills/*/SKILL.md`、可选 `<Target>/.gitignore` |
| 安全行为 | 已存在的仓库级 Copilot 指令不会被覆盖；用 marker 段追加/更新；`Project.md` 永不覆盖；`10_Notes` 同名文件默认跳过；重复安装不重复追加 |
| 业务目录 | 不创建、不移动、不重命名、不修改 `00`～`09`；只在摘要中提示缺失目录 |
| 依赖 | Windows PowerShell；Obsidian；GitHub Copilot；可选 GitHub Copilot CLI + 本地 Git（每日任务需要） |
| 部署命令 | `.\install.ps1 -Target D:\projects\my_hardware_project -SetupGit` |
| 每日任务命令 | `.\install.ps1 -Target D:\projects\my_hardware_project -SetupGit -RegisterDailyTask -DailyAt 03:00` |
| 强制更新 | `.\install.ps1 -Target D:\projects\my_hardware_project -Force`（只替换模板管理内容与 marker 段；不改 Project.md） |
| 与插件关系 | 不调用插件 API；保留 Markdown、wikilink、未知 frontmatter，供未来 adapter 整合 |
| 验证状态 | 已在临时目录验证：重复安装无重复 marker、已有用户指令被保留、业务文件不变；待实跑 Copilot CLI 定时任务 |
| 版本 | 1.1.1（2026-11-15） |

**部署到已有硬件项目**：

```powershell
D:\01_lixuan\01_AI\00_Project_Template\hardware-obsidian-copilot-template\install.ps1 `
  -Target D:\projects\my_hardware_project
```

**GitHub Copilot 格式**：

- 仓库级：`.github/copilot-instructions.md`
- 路径级：`.github/instructions/*.instructions.md`
- 路径级 frontmatter 使用 `applyTo` glob

---

### #7 scripthub-template

| 项 | 内容 |
|---|---|
| 定位 | **技能载荷**：一条轻量脚本开发与管理流水线，给目标项目/平台用（既不是工程骨架，也不是安装器） |
| 类型 | 拷贝式 —— 拷 `SKILL.md` + `reference/` + `preference/` 到目标平台的技能目录；目标项目首次运行由技能 bootstrap 出 `scripthub/` 空骨架。**无安装器、无外部依赖、不需要 git** |
| 适合 | 小脚本 / 单文件工具 / 功能简单的应用；脚本库检索与复用；经验沉淀；纯沙盒环境；zentGUI action / automated json task 等私有协议脚本 |
| 不适合 | 多模块 / 有接口契约 / 需门禁与协作的项目（用 #5/#6）；想把它装进 Codex 当常驻技能（**明确不要**） |
| 七步主线 | S1 需求澄清（设计树 + 前沿，一轮问完）→ S2 检索脚本库 → S3 读 lessonlearnt → S4 开发 → S5 自审 + 独立审查（两个都过）→ S6 评估并测试 → S7 知识沉淀（AI 判定 → 播报 → **用户拍板才写**） |
| S1 产物 | 单个 `requirement/<临时脚本名>_requirement.md`：逐轮问答记录 +（结尾追加）完整需求；**用户明确说"需求已经全部澄清清楚"**才算完成，完成时按最终需求改名为正式脚本名 |
| S2 三种结论 | ① 直接可用 → 告知哪个脚本，**不再开发**；提问时先把 S2 结论追加到需求文件末尾，用户确认可复用才删该文件并跳 S7、说不能复用则**只撤掉那段结论**再按 ②/③ 继续；② 部分可复用 → 给**可复用百分比** + 差距清单，**停下问用户**：迭代还是新建；③ 无相似 → 说明检索过的关键词，**进入 S3**（不是直接开发） |
| 落点与版本 | **第一版直接落 `scripts/`**（不带版本号）：单脚本无依赖 → `scripts/<脚本名>.后缀`；带依赖 → `scripts/<脚本名>/`（依赖通常是非 code 文件；code 依赖视为稳定版、不参与分支迭代，一旦需要迭代则该文件夹转"多脚本"）；多文件工程 / 多脚本 → `scripts/<工程名>/`。**出第二版**或用户说"验收通过"时才加载 `reference/versioning.md`；验收落地后 `tmp/` 里**版本号 ≤ 被验收版本**的版本删除 |
| lessonlearnt | 两级索引：`lessonlearnt.md` 一行一条（S3 只读它），命中才加载明细。**判定门槛写在 `SKILL.md` §1 的 S7**（非显然的坑 / 会再踩的坑 / 环境或协议限制），**写入需用户拍板**，**写法**（索引表 + 明细四节）在 `reference/lessonlearnt.md`。**用户偏好**不走 lessonlearnt，收进 `preference/`（写法见 `preference/README.md`，简短、不做两级加载） |
| 协议 guideline | `SKILL.md` §3 是**唯一登记处**（触发条件 → `reference/<名>.md`）；移植到别的平台新增协议只改那一张表 + 放一个文件 |
| 模板内容 | `SKILL.md`（流程 + 落点规则 + §3 注册表 + §5 按需加载清单 + S7 的 index/readme 写法）+ `reference/{README,versioning,lessonlearnt,zentgui-action,automated-json-task}.md` + `preference/{README,python}.md` + `README.md` + `AGENTS.md` |
| 按需加载 | `SKILL.md` §5 是**加载时机的唯一出处**（不放细则摘要，避免同一规则两处措辞打架）；覆盖 versioning / lessonlearnt / 协议 guideline / preference / `reference/` 与 `preference/` 的维护说明 |
| ⚠ 待补内容 | `reference/zentgui-action.md` 与 `reference/automated-json-task.md` 是**占位骨架**，不含真实语法（不了解该协议，且 §3 明令禁止推测）。填入前技能会**停下来问你**，不会瞎编 |
| 与 #5/#6 的边界 | 裁掉：章程 / 规格 / plan / tasks / worktree；**保留**：S5 独立审查（subagent）、S6 实测验证、S7 知识沉淀。超出适用范围时技能会建议改走正式工程流程 |
| 版本 | 1.2.0（2026-10-17）；两个协议 guideline 仍为**占位**，待用户填入 |

---

## 4. 新增模板时的约定

1. 一个模板一个独立子目录，**不要**把模板文件直接放在本目录根下。
2. 目录名用小写连字符英文（例：`xxx-template`），目录内必须有 `README.md`。
3. `README.md` 至少写清：用途 / 适用与不适用 / 目录结构 / 依赖 / 新建工程步骤 / 常用命令。
   若模板面向 Codex 使用，另加目录内 `AGENTS.md`（入口 + 部署命令 + 平台注意事项）。
4. 新增或修改模板后，同步更新本文件 §1 清单（含**能力类型**：领域脚手架、流程框架、
   知识库/Agent 工作区、技能载荷，以及**落地方式**：拷贝式 vs 安装式）、
   §2 定位表与选型规则、§3 详情。
5. 模板内不要提交 `.venv`、`__pycache__`、日志、密钥等本地产物。
