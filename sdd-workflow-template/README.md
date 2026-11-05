# SDD 工作流（#5）— spec-kit + superpowers + CE 三合一（零复制）

> **spec-kit 出骨架 · superpowers 出纪律 · CE 出复利**

本模板**不复制任何技能**：`superpowers` 与 `compound-engineering` 作为全局插件保持启用，
`spec-kit` 的 `.specify/` 骨架按需装进项目。本模板只提供两样东西——**一个 router** 和**一份阶段契约**，
再要求你在插件 UI 里**逐个关掉同槽位技能**，让每个阶段只剩一个 owner。

理由：跟上游一模一样的技能留在插件里，零维护、永远跟着上游更新；只有"有改动"才值得在项目里放副本。
本工作流一个技能都不改——它只用契约层覆盖上游预留的接缝。

## 目录结构

```
sdd-workflow-template/
├── WORKFLOW.md              # 阶段契约（唯一权威：阶段表 / 接缝 / 关停清单 / 小改动判据 / 状态文件）
├── skills/sdd-router/       # 总路由技能（本模板唯一分发的技能）
├── install.ps1              # 安装器：装 router + 契约 + AGENTS 段落 + 目录
├── AGENTS.md                # Codex 入口
└── README.md
```

## 依赖

- **全局插件保持启用**：`superpowers@openai-api-curated`、`compound-engineering@compound-engineering-plugin`
  （安装器会检查 `~/.codex/config.toml`，被设成 `enabled = false` 会直接报错退出）
- 可选：`spec-kit-template`（#4）装出的 `specify` CLI —— 只有 `-SpecKit` 时需要
- 目标项目应是 **git 仓库**（S6 隔离与 S12 收尾都依赖 git）

## 安装

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit    # 额外装 .specify/ 骨架
```

安装器不复制技能，但会打印**需要你手动关掉的技能清单**。

### 装完必须做的一步：在插件 UI 里逐个关掉同槽位技能

| 关掉 | 属于 | 抢谁的槽 |
|---|---|---|
| `ce-brainstorm` | CE | S1 澄清 |
| `ce-plan` | CE | S4 计划 |
| `ce-work` / `ce-worktree` | CE | S8 执行 / S6 隔离 |
| `ce-commit-push-pr` / `lfg` | CE | S12 收尾 / 整个流程 |
| `engineering/tdd` / `engineering/code-review` | mattpocock | S9 编码 / S10 评审 |
| `engineering/implement` / `engineering/implement-spec` | mattpocock | S8 执行 |
| `engineering/to-spec` / `engineering/to-tickets` | mattpocock | S3 规格 / S5 任务 |

**superpowers 一个都不用关**（14 个技能全是本工作流的 owner 或轮外工具）；kicad-happy 不冲突。

`-SpecKit` 还会自动把 3 个与 superpowers 硬冲突的 spec-kit 技能移到 `.sdd/disabled-skills/`
（`speckit-implement` / `speckit-converge` / `speckit-taskstoissues`）——它们在项目里是普通文件、
不受插件开关管理，所以直接移走最干净，且可随时搬回。

## 用起来

在目标项目的 Codex 会话里说一次 **"走 SDD 流程"**，之后由 `sdd-router` 一步步调度：

```
S0 分流 → S1 澄清(P1 确认) → S2 章程 → S3 规格(P2) → S4 计划 → S5 任务(P3)
→ S6 worktree → S7 细化 → S8 执行(内含 TDD/评审/验证) → S12 收尾(人工选) → S13 沉淀
```

小改动不该跑全流程：`WORKFLOW.md` §4 给了判据（借 `ce-brainstorm` 的分流思想），
满足时直接跳到 S8，只跑执行→沉淀。

## 为什么能拼在一起（上游原文预留的接缝）

| 槽位 | owner | 依据 |
|---|---|---|
| 澄清（章程之前） | `superpowers:brainstorming` | 原文 "MUST use this before any creative work" |
| 章程 → 规格 → 计划 → 任务 | `speckit-*` | 上游 SDD 主线，产物落 `specs/<nnn>-<slug>/` |
| 隔离 | `superpowers:using-git-worktrees` | 原文 "Prefer your platform's native worktree tools … Never fight the harness" |
| 细化 | `superpowers:writing-plans` | 原文允许覆盖计划路径 → 覆盖为 `specs/…/exec-plan.md` |
| 执行 | `superpowers:subagent-driven-development` | `executing-plans` 原文："有 subagent 就用它"，Codex App 在列 |
| 编码 / 评审 / 验证 | `test-driven-development` / `requesting-code-review`+`receiving-code-review` / `verification-before-completion` | 每任务三件套 |
| 收尾 | `finishing-a-development-branch` | 原文的 merge / PR / 保留 / 丢弃 菜单 |
| 沉淀 | `ce-compound` | 固化成 `solutions/`，供后续检索 |

## 已知边界

- **技能描述有总预算**：Codex 内含 `SkillMetadataBudget`，超预算会"整批丢弃技能描述"。
  这是执行关停清单的第二个理由。
- **关停状态写在 `~/.codex/config.toml`**：`[[skills.config]]` + `name = "插件名:技能叶子名"` +
  `enabled = false`（插件 UI 只是它的图形界面，所以状态可被脚本核对；但配置是全局的，
  换机器 / 重装后要重做一遍）。
- **轮外同槽**：debug 槽只留 `ce-debug`（`systematic-debugging` 已关）、`ce-prototype` 与 mattpocock 的 prototype、
  `ce-handoff` 与 mattpocock 的 handoff 属同槽轮外工具，§3 给了"可选关"建议。
- **零复制依赖插件启用**：若把 superpowers / CE 整插件关掉或卸载，装了本工作流的项目会失去技能。

## 版本

- 2.0.0（2026-10-16）：改为**零复制**（v1.0.0 会复制 28 个技能，该路径已废弃）
- 上游基线：superpowers（`openai-api-curated`）、compound-engineering `3.30.5`、spec-kit `1.2.1.dev0`
