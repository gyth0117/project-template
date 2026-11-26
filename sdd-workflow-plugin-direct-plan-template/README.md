# SDD 工作流（#11）— 零复制 · `tasks.md` 即执行计划

从 [#5](../sdd-workflow-template/README.md) fork，并采用 [#9](../sdd-workflow-portable-direct-plan-template/README.md)
的单计划结构：

> **删掉 S7「细化」，原 S8 执行重编号为 S7**：不再产生 `exec-plan.md`。
> **S5 直接产出执行计划**：`tasks.md` 的每个任务是 `### Task N:` 块，含精确文件路径、
> 接口、2–5 分钟步骤和验证命令。
> **仍然零复制**：superpowers / compound-engineering 技能来自全局插件，不随模板复制。

> spec-kit 出骨架 · superpowers 出纪律 · CE 出复利

## 与 #5 / #9 的关系

| 模板 | 技能来源 | 计划结构 | 适用机器 |
|---|---|---|---|
| #5 | 全局插件，零复制 | `tasks.md` + `exec-plan.md` | 已装并启用 superpowers / CE |
| #9 | 模板自带 `vendor/` | `tasks.md` 单计划 | 没装插件，或要完全可移植 |
| **#11** | **全局插件，零复制** | **`tasks.md` 单计划** | **已装并启用 superpowers / CE** |

#11 与 #9 的流程行为对齐：同样有 S1–S5 的 `ce-doc-review` 审查、P1/P2/P3/P4 门禁，
以及 `.sdd/artifacts.yaml` 冻结台账。差别是 #11 不复制第三方技能，因此必须执行
`WORKFLOW.md` §3.1 的单技能关停清单。

## 为什么合并 S5 / S7

旧版 `tasks.md`（交付单元）与 `exec-plan.md`（执行步骤）覆盖同一批任务。
维护两份会漂移，尤其当 `tasks.md` 的 T-ID 与 `exec-plan.md` 不再对应时。

本版把 2–5 分钟步骤直接放进 S5 的 `tasks.md`：

- 每个任务使用 `### Task N:`，可被 `subagent-driven-development` 的 `task-brief` 提取；
- 有 `## Global Constraints`，派发和评审都从同一处读取绑定约束；
- 有 `**Files:**`、`**Interfaces:**`、`**Verify:**` 和可执行步骤；
- S7 直接执行 `tasks.md`，不再经过细化阶段。

**代价**：P4 审的是步骤级最终计划，文档比 #5 的 `tasks.md` 大。

## 目录结构

```text
sdd-workflow-plugin-direct-plan-template/
├── WORKFLOW.md                    # 阶段契约（S1–S12，无 S7 细化）
├── skills/
│   ├── sdd-router/                # 项目级路由
│   └── speckit-tasks/SKILL.md     # 覆盖 specify init 生成的项目级技能
├── templates/tasks-template.md    # spec-kit 优先级 1 的 tasks 模板
├── scripts/artifact-hash.ps1      # 归一化 SHA-256
├── install.ps1                    # 零复制安装器
├── THIRD-PARTY-NOTICES.md         # spec-kit 覆盖来源与本地修改
├── AGENTS.md                      # 模板自身入口说明
└── README.md
```

模板没有 `vendor/`。superpowers 与 compound-engineering 的所有技能都由全局插件提供。

## 依赖

- `superpowers@openai-api-curated` 已安装并启用；
- `compound-engineering@compound-engineering-plugin` 已安装并启用；
- [#4 spec-kit-template](../spec-kit-template/README.md) 提供的 `specify` CLI；
- 目标项目是 git 仓库，S6 隔离与 S11 收尾依赖 git；
- `ce-doc-review` 可用，S1–S5 的审查前置依赖它。

安装器会检查插件缓存目录和 `~/.codex/config.toml`；任一插件缺失或 `enabled = false` 会退出。

## 安装

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-plugin-direct-plan-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit  # 升级时重跑，router/契约会覆盖更新
```

安装后目标项目会得到：

```text
<Target>/.agents/skills/sdd-router/             # 唯一新增的路由技能
<Target>/.agents/skills/speckit-tasks/SKILL.md  # 覆盖 specify init 生成的项目级技能
<Target>/.specify/templates/overrides/tasks-template.md
<Target>/.sdd/WORKFLOW.md
<Target>/.sdd/THIRD-PARTY-NOTICES.md
<Target>/.sdd/artifacts.yaml
<Target>/.sdd/scripts/artifact-hash.ps1
<Target>/.sdd/disabled-skills/                  # 3 个硬冲突 speckit-* 技能
<Target>/AGENTS.md                              # 幂等路由段
<Target>/specs/  solutions/
```

不会复制 superpowers / compound-engineering 的任何技能。

## 插件内要关掉的技能

完整清单和理由见 `WORKFLOW.md` §3.1。核心是：

- CE：`ce-brainstorm`、`ce-plan`、`ce-work`、`ce-worktree`、`ce-commit-push-pr`、`lfg`；
- mattpocock：`engineering/tdd`、`engineering/code-review`、`engineering/implement`、
  `engineering/implement-spec`、`engineering/to-spec`、`engineering/to-tickets`；
- superpowers：`writing-plans`。它会再生成一份计划，和 `tasks.md` 单计划冲突。

不要关闭 superpowers、compound-engineering 整插件；#11 依赖它们提供技能。

## 用起来

在目标项目中先说一次 **“走 SDD 流程”**：

```text
S0 分流 → S1 澄清(审查→P1) → S2 章程(审查→P2) → S3 规格(审查→P3)
→ S4 技术计划(审查→冻结，无人工门禁) → S5 执行计划(审查→P4)
→ S6 worktree → S7 执行(内含 S8 TDD / S9 评审 / S10 验证)
→ S11 收尾(人工选) → S12 沉淀
```

小改动走 S5-lite：跳过 S1–S4，由 `speckit-tasks mode:s5-lite` 生成单任务
`tasks.md`，仍要审查、P4、S6 和 S7–S12。

## 零复制的 task-brief 约束

全局插件的 `task-brief` 不做本地修改。它从 `### Task N` 开始截取，直到下一个 Task 标题。
因此本项目强制以下布局：

1. `## Global Constraints`、`## Dependency Graph`、`## AC Coverage`、`## P4 Gate` 全部放在前面；
2. 用 `## Task List` 引入任务列表；
3. 从 `### Task 1:` 到文件末尾只能连续排列任务块；
4. 任务之间和最后一个任务之后都不能放 `##` 标题。

这样连最后一个任务的简报也不会夹带附录或下一份计划内容。

## 已知边界

- **上游技能会随插件更新**：这是零复制的收益，也是行为漂移风险；升级插件后要复核 §2 的接缝。
- **`writing-plans` 必须关闭**：否则 brainstorming 可能另外生成计划。
- **spec-kit 覆盖仍是项目级文件**：`speckit-tasks` 和 tasks 模板由 #11 安装器覆盖，不属于全局插件。
- **阶段号与 #5/#6 不兼容**：#11 的 S7 是执行；P2=S2、P3=S3、P4=S5。
- **审查依赖 subagent**：没有 subagent 能力时不能跳过 S1–S5 审查。
- **状态文件不兼容**：同一个 feature 不要混用 #5、#9、#11 的 `.sdd/state.yaml`。

## 版本

- 1.0.0（2026-11-26）：从 #5 fork；
  删除 S7 细化，S5 直出执行计划；
  增加 S1–S5 审查与冻结、P4 门禁、S5-lite；
  保持零复制，只覆盖 spec-kit 项目级 tasks 技能与模板；
  `writing-plans` 进入全局关停清单。
- 上游基线：superpowers 插件（`openai-api-curated`）、compound-engineering `3.30.5`、
  spec-kit `1.2.1.dev0`（经 #4）
