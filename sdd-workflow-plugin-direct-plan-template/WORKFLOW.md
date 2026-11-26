# SDD 工作流（#11，零复制 · 直出执行计划）— 阶段契约

> 本文件是**唯一权威**。`sdd-router` 每次调度前必须先读它，禁止凭记忆复述流程。
> **前置**：superpowers / compound-engineering 全局插件必须已安装并启用；项目必须用
> `install.ps1 -SpecKit` 安装并具备 `.specify/`，否则不得启动 S1–S12。
> 三套上游各管一段：**spec-kit 出骨架 · superpowers 出纪律 · CE 出复利**。
> 设计原则：**每个槽位只有一个 owner**，其余同槽位技能一律排除（见 §3），这是"技能互相抢"的根治手段。
>
> **与 #5 的主要区别**：#5 有 S7「细化」把 `tasks.md` 展开成 `exec-plan.md`；
> **#11 删掉 S7 细化，原 S8 执行重编号为 S7**，让 `speckit-tasks` 在 S5 直接产出
> **可执行计划**（`### Task N` 块）。#11 仍是**零复制**：superpowers / CE 技能全部来自全局插件。

## 1. 阶段表

| 阶段 | 唯一 owner 技能 | 产物 | 出口门禁 |
|---|---|---|---|
| S0 分流 | `sdd-router` | `.sdd/state.yaml` | §4 小改动判据 |
| S1 澄清 | `superpowers:brainstorming` | `specs/<nnn>-<slug>/design.md` | 审查≤3轮 → **P1** |
| S2 章程 | `speckit-constitution` | `.specify/memory/constitution.md` | 审查≤3轮 → **P2** |
| S3 规格 | `speckit-specify`（需要时 `speckit-clarify`） | `spec.md` | 审查≤3轮 → **P3** |
| S4 技术计划 | `speckit-plan` | `plan.md` | 审查≤3轮（无人工门禁） |
| S5 执行计划 | `speckit-tasks` | `tasks.md`（**执行计划**：每个 `### Task N` 含文件路径、接口、2–5 分钟步骤、验证命令） | 审查≤3轮 → **P4** |
| S6 隔离 | `superpowers:using-git-worktrees` | worktree + 分支 | 基线测试先跑通 |
| S7 执行 | `superpowers:subagent-driven-development` | 代码 + 每任务 ledger | 每任务两段式评审 |
| S8 编码纪律 | `superpowers:test-driven-development` | 测试 + 实现 | RED→GREEN→REFACTOR |
| S9 评审 | `superpowers:requesting-code-review` → `receiving-code-review` | 评审结论 | Critical/Important 阻塞推进 |
| S10 验证 | `superpowers:verification-before-completion` | 验证证据 | 先跑命令再宣称完成 |
| S11 收尾 | `superpowers:finishing-a-development-branch` | merge / PR / 保留 / 丢弃 | **人工选** |
| S12 沉淀 | `ce-compound` | `solutions/` | — |

S8 / S9 / S10 由 S7 内部按每任务触发，不需要人工逐步推进；其余阶段一步一停。

## 2. 接力契约（上游接缝与本版的硬约束）

1. **S5 即 plan（本版核心）**：`tasks.md` 直接作为 `subagent-driven-development` 的输入。
   它必须满足该技能的三条机器契约：
   - 有 `## Global Constraints` 一节（派发与评审都要从它逐字取绑定要求）；
   - 每个任务用 **`### Task <整数>:`** 标题（`scripts/task-brief` 只认 `^#+\s+Task\s+[0-9]+`）；
   - 标题下给 `**Files:**`、`**Interfaces:**`、2–5 分钟步骤与 `**Verify:**` 命令。
   - **零复制约束**：不能改全局插件里的 `task-brief`，所以所有 `##` 标题必须放在任务列表之前；
     从 `### Task 1:` 到文件末尾只能连续排列任务块，不得在任务之间或末尾放 `##` 标题。
   **禁止另写 `exec-plan.md`、`docs/superpowers/plans/*` 或任何第二份计划。**
2. **执行模式选择**：`superpowers:executing-plans` 原文写 "Superpowers works much better with access to subagents（Claude Code / Codex CLI / Codex App / Copilot CLI / Gemini CLI 都算）；有 subagent 就用 `subagent-driven-development`"。
   → 本工作流固定用 **S7 `subagent-driven-development`**；`executing-plans` 只作备用（无 subagent 时），同样直接读 `tasks.md`。
3. **隔离优先原生工具**：`superpowers:using-git-worktrees` 原文 "Prefer your platform's native worktree tools … Never fight the harness"。
   → Codex 下用原生 worktree 工具；不可用时才回退 `git worktree add`。
4. **S1 收尾覆盖**：`brainstorming` 原文结尾写 "invoke writing-plans"。本版把
   `writing-plans` 列入全局关停清单，该指令一律由 router 覆盖为：P1 通过 → 进入 S2。
   任何时候看到这条指令都忽略它。

**粒度分工（只有两份文档，不重叠）**：

| 文件 | owner | 粒度 |
|---|---|---|
| `plan.md` | speckit-plan | 技术方案与架构决策（为什么这么做） |
| `tasks.md` | speckit-tasks | **唯一执行计划**：`### Task N` 块，含精确文件路径、接口、2–5 分钟步骤、验证命令 |

> 不要再产生第三份计划文档。若某阶段觉得 `tasks.md` 不够细，正确动作是回 S5 修 `tasks.md`，
> 不是新开一份 `exec-plan.md`。

### 2.1 S1–S5：审查 → 门禁 → 冻结

每个阶段按固定顺序收尾，**不得跳过审查直接进人工门禁**：

```
阶段产物 → ce-doc-review（≤3 轮）→ [P 门禁] → 冻结
```

| 阶段 | 审查 | 人工门禁 | 冻结条件 |
|---|---|---|---|
| S1 `design.md` | `ce-doc-review` | P1 | 审查 pass + P1 |
| S2 `constitution.md` | `ce-doc-review` | P2 | 审查 pass + P2 |
| S3 `spec.md` | `ce-doc-review` | P3 | 审查 pass + P3 |
| S4 `plan.md` | `ce-doc-review` | 无 | 审查 pass |
| S5 `tasks.md` | `ce-doc-review` | P4 | 审查 pass + P4 |

**审查规则（router 执行，不是建议）**：

1. 用 `ce-doc-review mode:non-interactive <artifact>` 派一个**全新上下文 subagent**；
   用该技能的**默认 persona 选择**（coherence + feasibility 常态，条件 persona 按信号激活），
   **不强制 adversarial**。
   - subagent 只拿：产物路径、上游已冻结产物路径、文档类型；**不要塞会话历史**。
   - 文档类型：S1/S2/S3 = `requirements`；S4/S5 = `plan`。
   - S5-lite 的审查上下文只含 `tasks.md` 与**实际存在**的已冻结上游产物；缺 spec/plan 是预期状态。
2. 显式给 subagent `edit authority: none`——只审不改；修改由阶段 owner 做。
   审查前记一次产物哈希，审查后再算一次；不一致 → reviewer 改了文件，**本轮作废并停下**。
3. 阻塞判据：`severity ∈ {P0,P1}` 且 `confidence ≥ 75`。P2/P3 或 confidence 50 只记录，不阻塞。
4. 不 pass → 阶段 owner 修 → 下一轮；第 2/3 轮把上一轮报告作为 decision primer，避免重复提已决定的问题。
5. **每个阶段最多 3 轮**。3 轮后仍有阻塞项 → 停下，报未解决项与每轮改动，请你裁决
   （放宽 / 缩小范围 / 增加预算）。
6. 审查 subagent 未完成（persona 失败、覆盖不全）**不算 pass**；在预算内重试或停下说明。
7. 人工门禁提出修改 → 产物变了 → **必须回到审查**（消耗下一轮）；预算耗尽则停下请示。
8. 审查报告由 router 落盘：`specs/<nnn>-<slug>/reviews/<stage>-round<N>.md`
   （reviewer 自己不写文件）。

### 2.2 批准台账 `.sdd/artifacts.yaml`

`state.yaml` 只记"我在哪"；批准与冻结记在 `.sdd/artifacts.yaml`（**router 是唯一写者**）：

```yaml
schema: 1
feature: 001-android-audio-analyzer
history: []
artifacts:
  design:
    path: specs/001-android-audio-analyzer/design.md
    stage: S1
    gate: P1
    review:
      rounds: 2
      verdict: pass
      sha256: <normalized-sha256>
      report: specs/001-android-audio-analyzer/reviews/S1-round2.md
    human:
      verdict: pass
      sha256: <normalized-sha256>
      at: 2026-11-14T10:00+08:00
    frozen:
      sha256: <normalized-sha256>
      at: 2026-11-14T10:00+08:00
  constitution:
    path: .specify/memory/constitution.md
    stage: S2
    gate: P2
    review: { rounds: 1, verdict: pass, sha256: <normalized-sha256>, report: specs/001-android-audio-analyzer/reviews/S2-round1.md }
    human: { verdict: pass, sha256: <normalized-sha256>, at: 2026-11-14T10:20+08:00 }
    frozen: { sha256: <normalized-sha256>, at: 2026-11-14T10:20+08:00 }
```

- 哈希口径：UTF-8、CRLF→LF、去行尾空白、统一单个结尾换行，再 SHA-256（小写十六进制）。
- 计算工具：`.sdd/scripts/artifact-hash.ps1 -Path <artifact>`；POSIX 用等价的 UTF-8/LF/
  去行尾空白归一化后 `sha256sum`。
- S1/S2/S3/S5：冻结哈希必须同时等于 `review.sha256` 与 `human.sha256`；三者不等 → 不允许冻结。
- S4：`human: null`；冻结哈希必须等于 `review.sha256`。
- router 每次调度前重算所有已冻结产物的哈希；任一不匹配 → 停，报期望/实际与所属门禁。

### 2.3 解冻与级联失效

- 改 `design.md` → 清除 design 及 constitution/spec/plan/tasks 的 `review/human/frozen`，回退 S1。
- 改 `constitution.md` → 清除 constitution/spec/plan/tasks 的 `review/human/frozen`，回退 S2。
- 改 `spec.md` → 清除 spec/plan/tasks 的 `review/human/frozen`，回退 S3。
- 改 `plan.md` → 清除 plan/tasks 的 `review/human/frozen`，回退 S4。
- 改 `tasks.md` → 清除 tasks 的 `review/human/frozen`，回退 S5。
- 只有明确指令 `解冻 P<N>` / `解冻 S<N>` 才能清记录；清完把 `state.stage` 回退到对应阶段，
  理由写入 `history`。
- **§4 小改动不能绕过冻结校验**：只要触碰已冻结产物，仍按本节处理。

## 3. 同槽位技能：冲突处理

本版（#11）**零复制**：superpowers 与 compound-engineering 技能全部来自全局插件。
`install.ps1` 只在项目里安装 `sdd-router`、覆盖 spec-kit 自己生成的 `speckit-tasks`，
不会复制任何插件技能。

因此 **superpowers / compound-engineering 必须保持整插件启用**；
需要收敛的是下面 §3.1 的单技能开关，不是整插件。

> **关停判据**（不只服务本工作流）：① 两个技能**触发面重合**（同一句话能同时命中）就要收敛一个，
> 否则**任何会话**都可能出现"同一请求走不同流程"的不确定；② 触发面能分清的（例如"生成想法" vs
> "澄清需求"）不算冲突，都留；③ 与工作流无关的通用冲突也在这里一并清掉——
> 目标是**所有会话都不冲突**。

### 3.1 若本机启用了插件，要关掉的

| 关掉 | 属于 | 抢谁的槽 | 理由 |
|---|---|---|---|
| `ce-brainstorm` | compound-engineering | S1 澄清 | 与 superpowers:brainstorming 同槽（其"小改动判据"已吸收进 §4） |
| `ce-plan` | compound-engineering | S4 计划 | 与 speckit-plan 同槽 |
| `ce-work` | compound-engineering | S7 执行 | 与 subagent-driven-development 同槽 |
| `ce-worktree` | compound-engineering | S6 隔离 | 与 using-git-worktrees 同槽 |
| `ce-commit-push-pr` | compound-engineering | S11 收尾 | 与 finishing-a-development-branch 同槽（后者含选项菜单） |
| `lfg` | compound-engineering | 全流程 | 自主端到端跑到开 PR，与本工作流"一步一步"直接冲突 |
| `engineering/tdd` | mattpocock-skills | S8 编码 | 与 superpowers:test-driven-development 同槽 |
| `engineering/code-review` | mattpocock-skills | S9 评审 | 与 requesting/receiving-code-review 同槽 |
| `engineering/implement` | mattpocock-skills | S7 执行 | 与 subagent-driven-development 同槽 |
| `engineering/implement-spec` | mattpocock-skills | S7 执行 | 同上 |
| `engineering/to-spec` | mattpocock-skills | S3 规格 | 与 speckit-specify 同槽 |
| `engineering/to-tickets` | mattpocock-skills | S5 任务 | 与 speckit-tasks 同槽 |
| `writing-plans` | superpowers | S5 计划 | 会再生成一份执行计划，与 `tasks.md` 单一计划冲突 |

<!-- disable-list: ce-brainstorm, ce-plan, ce-work, ce-worktree, ce-commit-push-pr, lfg, engineering/tdd, engineering/code-review, engineering/implement, engineering/implement-spec, engineering/to-spec, engineering/to-tickets, writing-plans -->

**superpowers 的 `writing-plans` 必须关闭**：其余技能保留为本工作流的 owner 或轮外工具；
`systematic-debugging` 是否保留取决于本机 debug 槽选择，本契约默认用 `ce-debug`。
kicad-happy 全部保留（硬件领域技能，不抢本流程的槽）。

### 3.2 项目里要移出的（不是插件，UI 管不到）

`specify init` 会把下列技能装进 `<Target>/.agents/skills/`，它们是**普通文件**，要在项目里处理：

| 移出 | 理由 |
|---|---|
| `speckit-implement` | **硬冲突**：会自驱实现，与 superpowers 的执行纪律并行两套 |
| `speckit-converge` | 同上；按 spec-kit 的收敛循环重跑实现 |
| `speckit-taskstoissues` | 需要 GitHub issue 远端，本工作流不依赖 |

`install.ps1 -SpecKit` 会自动把这 3 个目录移到 `<Target>/.sdd/disabled-skills/`：
**不在技能根下所以不会被加载**，同时保留可恢复。

另外会覆盖两个 spec-kit 项目级文件，它们不是全局插件副本：

- `.agents/skills/speckit-tasks/SKILL.md`：把 checklist 输出改为 `### Task N:` 执行计划；
- `.specify/templates/overrides/tasks-template.md`：保证任务块连续且所有 `##` 段位于任务列表之前。

### 3.3 可选关（同槽轮外工具，看个人偏好）

| 技能 | 说明 |
|---|---|
| `productivity/handoff` | 与 `ce-handoff` 同槽；两个都是轮外工具，留一个够用 |
| `engineering/prototype` | 与 `ce-prototype` 同槽 |
| `engineering/diagnosing-bugs` | **建议关**：第三个 debug 技能，契约里根本没有它的位置 |
| `productivity/grilling`、`productivity/grill-me`、`engineering/grill-with-docs` | 与 S1 brainstorming 部分重叠（都在盘问需求） |
| `ponytail-review` | 与 S9 评审重叠（ponytail 本体建议留着） |
| `ce-bakeoff` | 让多个方案互相竞争的重流程，本工作流不用；触发面窄但不关会在大改动时抢 S4 |
| `engineering/pr`（mattpocock） | 只写 PR 文案，与 S11 收尾菜单轻微重叠；触发面窄，可留 |
| `ce-pov` | 与你的常驻 `critical-thinking` **触发面重合**（都接"评估 / 质疑 / 审视一个方案"）。若你不需要"召集其他模型做裁决"这个功能，就关掉它，只留中文的常驻纪律 |

`ce-debug` **不可选关**：它是 §7 的 debug owner。上游 `systematic-debugging` 与本版 `ce-debug`
触发面重合，本版默认只保留 `ce-debug`；不要把 `ce-debug` 当成可选项关掉。

> 关停状态**就写在 `~/.codex/config.toml` 里**（`[[skills.config]]` 块：`name = "插件名:技能叶子名"`
> + `enabled = false`）——插件 UI 只是它的图形界面，所以可以脚本核对。
> 本版零复制，插件的整插件启用状态是硬依赖；只有单技能开关需要按本节处理。

### 3.4 默认保留（#11 owner 与轮外能力）

清理插件时，除 §3.3 明确可关的以外，**不要**动这些——它们是本工作流的 owner
或契约里点名的轮外工具；关掉 owner 会断链，关掉轮外工具会削减能力：

| 技能 | 角色 |
|---|---|
| `brainstorming` | **S1 澄清 owner**（关掉 S1 就没有 owner 了） |
| `using-git-worktrees`、`executing-plans` | S6 / 执行后备 owner |
| `subagent-driven-development` | **S7 执行 owner** |
| `test-driven-development` | **S8 编码 owner** |
| `requesting-code-review`、`receiving-code-review` | **S9 评审 owner** |
| `verification-before-completion` | **S10 验证 owner** |
| `finishing-a-development-branch` | **S11 收尾 owner** |
| `ce-debug`、`dispatching-parallel-agents`、`using-superpowers`、`writing-skills` | §7 轮外工具（本版 debug owner 是 `ce-debug`） |
| `ce-compound` | **S12 沉淀 owner** |
| `ce-doc-review` | **S1–S5 审查工具**（审查前置；关掉就没有门禁） |
| `ce-code-review`、`ce-simplify-code`、`ce-test-browser`、`ce-commit`、`ce-handoff`、`ce-compound-refresh`、`ce-explain`、`ce-ideate`、`ce-prototype`、`ce-noslop` | §7 轮外工具 |

`spec-kit` 的 `speckit-constitution`/`speckit-specify`/`speckit-clarify`/`speckit-plan`/`speckit-tasks`
同样属于 §1 的 owner，不要删（§3.2 只移出 `implement`/`converge`/`taskstoissues`）。

> `ponytail` 是**常驻模式**（hook 注入），不靠关技能解决：两个"流程型"技能与它冲突时，
> 直接在该会话说「normal mode」或「stop ponytail」即可，`WORKFLOW.md` §4 的小改动判据本身也与 YAGNI 一致。

## 4. 小改动判据（来自 ce-brainstorm，已吸收）

**不是所有改动都值得跑完整流程。** 同时满足以下全部条件时，走 **S5-lite**：

- 单文件或少文件、无接口/契约变化、无跨模块影响
- 不需要新架构决策，需求一句话能说清
- 现有测试能覆盖，或新增测试少于 1 个用例

**S5-lite**：跳过 S1–S4，由 `speckit-tasks mode:s5-lite` 生成只含一个 `### Task 1`
的 `tasks.md`。有 spec/plan 就引用；没有就不读、不伪造，改为在 Task 1 内写清目标、边界、
精确文件路径和验证命令。仍要求目标项目已有 `.specify/` 骨架，
仍按 §2.1 跑 `ce-doc-review`（≤3 轮）→ P4 → S6（若已在独立 worktree 可跳过）→ S7→S12。
**不得跳过 S5-lite 直接进 S7**——S7 的唯一输入是 `tasks.md`。

如果已有 `tasks.md` 且已冻结：先按 §2.3 执行 `解冻 S5`（或 `解冻 P4`），再追加单任务并重走审查+P4；
不得直接改冻结文件。

否则从 S1 开始；**拿不准就从 S1 开始**（多问一轮的成本远低于返工）。

## 5. 状态文件

`<Target>/.sdd/state.yaml`：

```yaml
feature: 001-photo-organizer   # 无进行中 feature 时写 null
stage: S4                      # 当前阶段编号
owner: speckit-plan            # 当前 owner 技能
worktree: null                 # S6 后的 worktree 路径
updated: 2026-10-16
```

规则：每阶段结束由 router 更新；`stage` 只前进或显式回退（回退要在会话里说明原因）。

> 批准/冻结记录**不在本文件**，见 §2.2 的 `.sdd/artifacts.yaml`。

## 6. 调用方式

在本项目的 Codex 会话里说一次 **"走 SDD 流程"**（或 `/sdd-router`），之后每一步都由它调度，
不需要你记技能名。中间要插别的工具（调试、简化、解释）时直接说，router 不抢这些轮外请求。

## 7. 轮外工具箱（不抢槽位，随时可用）

| 技能 | 用途 |
|---|---|
| `ce-debug` | 遇到 bug / 测试失败时的诊断循环（**本工作流的 debug owner**） |
| `superpowers:dispatching-parallel-agents` | 2+ 个互不依赖的任务并行派发 |
| `superpowers:writing-skills` | 写/改技能本身 |
| `ce-code-review` | 独立评审（内含 `learnings-researcher` persona，会去读 `solutions/`） |
| `ce-simplify-code` | 已定稿代码的简化 |
| `ce-test-browser` | 浏览器端验证 |
| `ce-commit` | 单次提交 |
| `ce-handoff` | 会话交接快照 |
| `ce-compound-refresh` | 维护/清理已沉淀经验 |
| `ce-explain` / `ce-pov` / `ce-ideate` / `ce-prototype` / `ce-noslop` | 解释 / 判定 / 找想法 / 原型 / 去 AI 味 |

> `ce-doc-review` **不是轮外工具**：它是 S1–S5 的审查前置，见 §2.1。

> 调试槽只留**一个** owner：**本工作流用 `ce-debug`**（与你在主机器上的选择一致）。
> 代价：superpowers 的 `using-superpowers` 内部把 "Fix this bug" 路由给
> `superpowers:systematic-debugging`。若本机保留它，会与 `ce-debug` 抢同一个槽；
> 建议按 §3.3 只留一个。若想跟随上游路由，就启用 `systematic-debugging`、关闭 `ce-debug`，
> 并同步本节 owner 名。
> **代替规则**：任何时候 `using-superpowers` 让你去用 `systematic-debugging`，一律改用 `ce-debug`。

## 8. 为什么没有 "S7 细化"（设计记录）

本版**刻意删除了** #5 的 S7（`writing-plans` → `exec-plan.md`）；
原 S8「执行」重编号为 **S7**。原因与约束：

- 旧版的 `exec-plan.md` 与 `tasks.md` 任务范围完全一致（同一个项目里是同一批 127 个 T-ID），
  只多出 2–5 分钟步骤；实际产出里还夹了三块纯复述（AC 覆盖表、文件结构树、Global Constraints），
  维护两份必然漂移。
- 现在把"2–5 分钟步骤"下沉到 S5：`speckit-tasks` 直接产出可执行计划（`### Task N` 块），
  P4 审的就是最终执行计划，不存在"审完再展开"的二次翻译。
- 代价：P4 的评审对象比 #5 大得多（要读步骤级细节）。这是有意用**一次评审**换**一份文档**。
- `writing-plans` 作为全局技能保留在插件中但必须关闭；`brainstorming` 结尾那句
  "invoke writing-plans" 由 §2 第 4 条覆盖。
- 因为是零复制，项目不能修改全局 `task-brief`。因此 `tasks.md` 采用连续任务布局：
  所有 `##` 段在任务列表之前，`### Task 1:` 到 EOF 只有任务块；这样原生 `task-brief`
  会在下一个任务标题处停止，不会把尾随章节带进任务简报。
- S1–S5 都加了 `ce-doc-review` 审查前置（默认 persona，最多 3 轮），P1/P2/P3/P4 在审查 pass 之后才开放。
- S4 没有人工门禁，但仍有审查 + 冻结；S1/S2/S3/S5 是"审查 + 人工门禁"双条件冻结。
- 冻结用 `.sdd/artifacts.yaml` 记录归一化 SHA-256，不把 `sign_off` 塞进产物本身。

**不要在没有同步修改 `task-brief` 输入契约的情况下把 S7 加回来**，否则会重新出现两份计划并互相漂移。
