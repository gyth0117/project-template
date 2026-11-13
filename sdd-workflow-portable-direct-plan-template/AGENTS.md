# SDD 工作流（#9，自带技能 · 直出执行计划，Codex 入口）

本目录是 **spec-kit + superpowers + compound-engineering 三合一**工作流的**自带技能版**载荷。
与 #6 的主要区别：**删除 S7「细化」，原 S8 执行重编号为 S7**；`tasks.md` 在 S5 就直接写成执行计划，
不存在 `exec-plan.md`。

工程细节以 `README.md` 为准；阶段契约以 `WORKFLOW.md` 为准。

## 硬性规则

1. **唯一入口是 router**：任何工作流请求先读 `skills/sdd-router/SKILL.md` + `WORKFLOW.md`，
   由它判定阶段并调度唯一 owner 技能。**禁止按记忆直接跑某个阶段的技能名。**
2. **只有一份计划**：`tasks.md` 就是执行计划（`### Task N:` 块）。**禁止**创建 `exec-plan.md`、
   `docs/superpowers/plans/*`；粒度不够就回 S5 改 `tasks.md`。
3. **`tasks.md` 的机器契约**：有 `## Global Constraints`；每个任务用 `### Task <整数>:` 标题；
   标题下有 `**Files:**`、`**Interfaces:**`、2–5 分钟步骤、`**Verify:**` 命令。
   `task-brief` 只认 `Task <整数>`，用 spec-kit 旧的 `- [ ] T001` 格式会切不出任务。
4. **同槽位技能唯一**：本版不带冲突技能（superpowers 12 + CE 14）；debug 槽只留 `ce-debug`。
   若目标机器另外启用了插件，按 `WORKFLOW.md` §3.1 在插件 UI 里关掉同槽技能。
5. **一次一步**：除 S7 内部子循环（S8/S9/S10）外，不替用户连跑多阶段；P1/P2/P3/P4/S11 是人工裁决点。
6. **本地修改要申报**：`speckit-tasks` 技能、tasks 模板、`task-brief` 都是本版改过的；
   改它们时同步 `THIRD-PARTY-NOTICES.md` 的"本地修改"表。
7. **S1–S5 审查与冻结**：每阶段先跑 `ce-doc-review mode:non-interactive`（默认 persona，≤3 轮），
   阻塞项为 `P0/P1` 且 `confidence ≥75`；审查 pass 后才允许 P 门禁。
   P1=S1、P2=S2、P3=S3、P4=S5；S4 无人工门禁。冻结记录在 `.sdd/artifacts.yaml`，
   哈希用 `.sdd/scripts/artifact-hash.ps1` 计算；router 每次调度前校验，不匹配必须停。

## 部署到新项目（不要直接改本模板）

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-portable-direct-plan-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit -Force   # 更新副本后用
```

`-SpecKit` 是完整 SDD 流程的必需参数；不带时只安装 superpowers / CE 技能副本，不能启动 S1–S12。

安装后目标项目布局：

```
<Target>/.agents/skills/                      # 12 superpowers + 14 CE + sdd-router
<Target>/.agents/skills/speckit-tasks/        # -SpecKit 时被本模板覆盖
<Target>/.specify/templates/overrides/        # -SpecKit 时写入 plan-block tasks 模板
<Target>/.sdd/WORKFLOW.md                     # 阶段契约
<Target>/.sdd/THIRD-PARTY-NOTICES.md          # 上游声明 + 本地修改
<Target>/.sdd/artifacts.yaml                  # 审查/批准/冻结台账
<Target>/.sdd/scripts/artifact-hash.ps1       # 归一化 SHA-256
<Target>/.sdd/disabled-skills/                # -SpecKit 时移出的 3 个硬冲突技能
<Target>/AGENTS.md                            # 追加路由段落（幂等）
<Target>/specs/  solutions/                   # 产物目录
```

## Codex 使用注意

- 本版**不要求**插件启用；`.agents/skills` 是 Codex 识别的项目级能力位置。
- **阶段号/门禁号与 #5/#6 不兼容**（#9 的 S7 = 执行；P2=S2、P3=S3、P4=S5）。
  同一个项目不要混用安装器。
- 技能描述有**总预算**（`SkillMetadataBudget`）：超预算会整批丢弃技能描述，不要再往
  `.agents/skills/` 加契约里没有的技能。

## 关联

- `#6 sdd-workflow-portable-template`：上游基线（有 S7 细化、打包 13 个 superpowers 技能）。
- `#5 sdd-workflow-template`：零复制版（依赖全局插件）。
- `#4 spec-kit-template`：提供 `specify` CLI 与 `.specify/` 骨架（`-SpecKit` 依赖它）。
