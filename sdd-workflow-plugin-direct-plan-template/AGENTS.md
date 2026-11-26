# SDD 工作流（#11，零复制 · 直出执行计划，Codex 入口）

本目录是 **spec-kit + superpowers + compound-engineering 三合一**工作流的零复制安装载荷。
与 #5 的主要区别：**删除 S7「细化」，原 S8 执行重编号为 S7**；`tasks.md` 在 S5 直接写成执行计划，
不存在 `exec-plan.md`。

工程细节以 `README.md` 为准；阶段契约以 `WORKFLOW.md` 为准。

## 硬性规则

1. **唯一入口是 router**：任何工作流请求先读 `skills/sdd-router/SKILL.md` + `WORKFLOW.md`，
   由它判定阶段并调度唯一 owner 技能。**禁止按记忆直接跑某个阶段的技能名。**
2. **只有一份计划**：`tasks.md` 就是执行计划（`### Task N:` 块）。**禁止**创建 `exec-plan.md`、
   `docs/superpowers/plans/*`；粒度不够就回 S5 改 `tasks.md`。
3. **任务块必须连续**：所有 `##` 标题放在任务列表前；从 `### Task 1:` 到 EOF 只能有任务块。
   这是为了不改全局插件的 `task-brief` 也能正确切任务。
4. **零复制**：superpowers / compound-engineering 技能来自全局插件，不复制到项目。
   必须按 `WORKFLOW.md` §3.1 在插件 UI 里关掉冲突技能，尤其是 `writing-plans`。
5. **一次一步**：除 S7 内部子循环（S8/S9/S10）外，不替用户连跑多阶段；
   P1/P2/P3/P4 与 S11 是人工裁决点。
6. **S1–S5 审查与冻结**：每阶段先跑 `ce-doc-review mode:non-interactive`（默认 persona，≤3 轮），
   阻塞项为 `P0/P1` 且 `confidence ≥75`；审查 pass 后才允许 P 门禁。
   P1=S1、P2=S2、P3=S3、P4=S5；S4 无人工门禁。冻结记录在 `.sdd/artifacts.yaml`。
7. **`-SpecKit` 是必需参数**：完整流程必须有 `.specify/`；缺少时 router 不得启动 S1–S12。

## 部署到新项目（不要直接改本模板）

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-plugin-direct-plan-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit
```

安装器会检查全局插件是否启用，并覆盖 spec-kit 的项目级 `speckit-tasks` 技能与 tasks 模板。
它不会复制 superpowers / compound-engineering 技能。

安装后目标项目布局：

```text
<Target>/.agents/skills/sdd-router/             # 项目级路由
<Target>/.agents/skills/speckit-tasks/SKILL.md  # spec-kit 项目级覆盖
<Target>/.specify/templates/overrides/          # tasks 模板覆盖
<Target>/.sdd/WORKFLOW.md                       # 阶段契约
<Target>/.sdd/THIRD-PARTY-NOTICES.md            # 上游声明 + 本地修改
<Target>/.sdd/artifacts.yaml                    # 审查/批准/冻结台账
<Target>/.sdd/scripts/artifact-hash.ps1         # 归一化 SHA-256
<Target>/.sdd/disabled-skills/                  # 3 个硬冲突 speckit-* 技能
<Target>/AGENTS.md                              # 追加路由段落
<Target>/specs/  solutions/
```

## Codex 使用注意

- **插件必须保持启用**：`superpowers@openai-api-curated` 与
  `compound-engineering@compound-engineering-plugin` 是本模板的技能来源。
- **只关单技能，不关整插件**：冲突清单见 `WORKFLOW.md` §3.1。
- `writing-plans` 必须关闭；`brainstorming` 里要求调用它时，由 router 覆盖为 P1 通过后进入 S2。
- 阶段号/门禁号与 #5/#6 不兼容（#11 的 S7 = 执行；P2=S2、P3=S3、P4=S5）。
  同一个项目不要混用安装器。

## 关联

- `#5 sdd-workflow-template`：零复制基线（有 S7 细化、双计划）。
- `#9 sdd-workflow-portable-direct-plan-template`：自带技能的单计划版（可移植）。
- `#4 spec-kit-template`：提供 `specify` CLI 与 `.specify/` 骨架。
