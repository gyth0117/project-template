# SDD 工作流（#9）— 自带技能 · `tasks.md` 即执行计划

从 [#6](../sdd-workflow-portable-template/README.md) fork，**主要改动**：

> **删掉 S7「细化」，原 S8 执行重编号为 S7**：不再产生 `exec-plan.md`。
> **S5 直接产出执行计划**：`tasks.md` 的每个任务就是 `### Task N:` 块，含精确文件路径、接口、
> 2–5 分钟步骤与验证命令；S7 执行阶段直接读它。

> spec-kit 出骨架 · superpowers 出纪律 · CE 出复利

## 为什么合并 S5 / S7

旧版 `tasks.md`（交付单元）与 `exec-plan.md`（执行步骤）任务范围完全一致——同一个项目里是同一批
127 个 T-ID。实际产出里还夹了三块纯复述：AC 覆盖表、文件结构树、Global Constraints。
维护两份必然漂移，而且没人会同时更新它们。

本版把「展开成 2–5 分钟步骤」下沉到 S5，P4 审的就是最终执行计划，不存在"审完再展开"的二次翻译。

**代价**：P4 的评审对象比 #6 大得多（要读步骤级细节）。这是有意用**一次评审**换**一份文档**。

## 目录结构

```
sdd-workflow-portable-direct-plan-template/
├── WORKFLOW.md                    # 阶段契约（唯一权威；S1–S12，无 S7 细化）
├── skills/
│   ├── sdd-router/                # 总路由技能
│   └── speckit-tasks/SKILL.md     # 覆盖 spec-kit 的 tasks 产出格式（plan-block）
├── templates/tasks-template.md    # 安装到 .specify/templates/overrides/（优先级 1）
├── scripts/artifact-hash.ps1      # 归一化 SHA-256（冻结台账用）
├── vendor/                        # 自带技能副本（上游 MIT，随 LICENSE 一起）
│   ├── superpowers/skills/        # 12 个（不含 writing-plans）
│   └── compound-engineering/skills/  # 14 个
├── install.ps1                    # 安装器
├── THIRD-PARTY-NOTICES.md         # 上游声明 + 快照版本 + 本版本地修改
├── AGENTS.md                      # Codex 入口
└── README.md
```

## 依赖

- **不需要** Codex 插件（本版存在的理由）
- **完整 S1–S12 流程必须使用 `-SpecKit`**，并需要
  [#4 spec-kit-template](../spec-kit-template/README.md) 装出的 `specify` CLI；不带该参数只安装
  superpowers / CE 技能副本，不能启动 S1–S12
- 目标项目应是 **git 仓库**（S6 隔离与 S11 收尾都依赖 git）

## 安装

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-portable-direct-plan-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit -Force
```

`-SpecKit` 会在 `specify init` **之后**做两件覆盖：

1. `.specify/templates/overrides/tasks-template.md` ← 本模板的 plan-block 模板
2. `.agents/skills/speckit-tasks/SKILL.md` ← 本模板的覆盖版

覆盖目录 `.specify/templates/overrides/` 是 spec-kit 官方支持的**优先级 1** 位置，重跑 `specify init`
不会把它冲掉。

## 验证覆盖是否生效

装完后（或首次跑完 S5 后）检查 `tasks.md`：

```powershell
Select-String -Path specs\*\tasks.md -Pattern '^### Task \d+:'
Select-String -Path specs\*\tasks.md -Pattern '^## Global Constraints'
```

两条都要有输出。如果只看到 `- [ ] T001 ...`，说明覆盖没生效——检查上面两个覆盖文件是否在。

## 用起来

在目标项目的 Codex 会话里说一次 **"走 SDD 流程"**，之后由 `sdd-router` 一步步调度：

```
S0 分流 → S1 澄清(审查→P1) → S2 章程(审查→P2) → S3 规格(审查→P3)
→ S4 技术计划(审查→冻结，无人工门禁) → S5 执行计划(审查→P4)
→ S6 worktree → S7 执行(内含 S8 TDD / S9 评审 / S10 验证)
→ S11 收尾(人工选) → S12 沉淀
```

小改动不该跑全流程：`WORKFLOW.md` §4 给了判据，满足时走 **S5-lite**
（跳过 S1–S4，由 `speckit-tasks mode:s5-lite` 生成单任务 `tasks.md` → 审查 → P4 → S6 → S7→S12）。

## S1–S5 的审查与冻结

每个阶段固定顺序：**产物 → `ce-doc-review`（≤3 轮）→ [P 门禁] → 冻结**。

- 用 `ce-doc-review mode:non-interactive`，**默认 persona 选择**，不强制 adversarial。
- 阻塞判据：`P0/P1` 且 `confidence ≥ 75`；`P2/P3` 或 confidence 50 只记录。
- 门禁映射：**P1=S1、P2=S2、P3=S3、P4=S5**；S4 只有审查，没有人工门禁。
- 3 轮后仍不通过 → 停下请你裁决，不自动放行。
- 冻结记录在 `.sdd/artifacts.yaml`（归一化 SHA-256，用
  `.sdd/scripts/artifact-hash.ps1 -Path <artifact>` 计算）；router 每次调度前校验，
  任一冻结产物被改动就停。
- 解冻用 `解冻 P<N>` / `解冻 S<N>`，会级联清除下游的 `review/human/frozen` 并回退阶段。

## 已知边界

- **副本会过期**：`vendor/` 是 2026-10-16 的快照，上游改动不会自动进来。
- **`writing-plans` 不打包**：`brainstorming` 结尾那句 "invoke writing-plans" 由 `WORKFLOW.md` §2 第 4 条
  覆盖为「P1 通过 → 进入 S2」。
- **`task-brief` 有本地补丁**：`##` 级标题会结束当前任务块，这样 `## Phase` 与尾部章节不会漏进 brief。
- **阶段号/门禁号与 #5/#6 不同**：#9 的 S7 = 执行；P2=S2、P3=S3、P4=S5，
  而 #5/#6 是 P1/P2/P3。`.sdd/state.yaml` **不兼容**，同一个项目不要与 #5/#6 混用。
- **审查需要 subagent**：没有 subagent 能力时不能降级跳过审查，只能停。
- **技能描述有总预算**：Codex 的 `SkillMetadataBudget` 超预算会整批丢弃技能描述。

## 版本

- 1.1.2（2026-11-14）：修复安装器 here-string 中单反引号被 PowerShell 解释为 TAB/ESC，
  导致生成的 `AGENTS.md` 损坏
- 1.1.1（2026-11-14）：修正跨文件门禁编号、S5-lite、冻结台账示例与安装器插件检测的一致性
- 1.1.0（2026-11-14）：S1–S5 审查循环（`ce-doc-review` 默认 persona，≤3 轮）+
  `.sdd/artifacts.yaml` 冻结台账；P1=S1、P2=S2、P3=S3、P4=S5；S4 仅审查冻结；
  新增 `.sdd/scripts/artifact-hash.ps1`
- 1.0.0（2026-11-05）：从 #6 fork；删除 S7 细化（原 S8 执行重编号为 S7），S5 直出执行计划；
  覆盖 `speckit-tasks` 与 tasks 模板；`task-brief` 增加 level-2 边界补丁；`writing-plans` 不再打包
- 上游基线：superpowers 插件 `6.3.0`、compound-engineering `3.30.5`、spec-kit `1.2.1.dev0`（经 #4）
