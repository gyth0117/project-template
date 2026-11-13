# 第三方声明

本模板**内置**第三方技能源码副本（`vendor/`），随模板一起移植；上游均为 **MIT License**，
许可证全文已随副本放在各自目录下：

| 项目 | License | 内置内容 |
|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | MIT（`vendor/superpowers/LICENSE`） | `vendor/superpowers/skills/` 下 12 个技能：`brainstorming`、`using-git-worktrees`、`executing-plans`、`subagent-driven-development`、`test-driven-development`、`requesting-code-review`、`receiving-code-review`、`verification-before-completion`、`finishing-a-development-branch`、`dispatching-parallel-agents`、`using-superpowers`、`writing-skills`（**不含 `writing-plans`**：本版 S5 直接产出执行计划） |
| [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin) | MIT（`vendor/compound-engineering/LICENSE`） | `vendor/compound-engineering/skills/` 下 14 个技能：`ce-code-review`、`ce-commit`、`ce-compound`、`ce-compound-refresh`、`ce-debug`、`ce-doc-review`、`ce-explain`、`ce-handoff`、`ce-ideate`、`ce-noslop`、`ce-pov`、`ce-prototype`、`ce-simplify-code`、`ce-test-browser` |
| [github/spec-kit](https://github.com/github/spec-kit) | MIT（由 #4 `spec-kit-template` 提供，`-SpecKit` 时安装） | `.specify/` 骨架 + `speckit-*` 技能（不含 `implement`/`converge`/`taskstoissues`，见 WORKFLOW.md §3.2）。本版还在 `skills/speckit-tasks/` 覆盖了 tasks 的产出格式，并在安装时写入 `.specify/templates/overrides/tasks-template.md` |

## 本版对上游文件做的本地修改（#9）

| 文件 | 修改 | 原因 |
|---|---|---|
| `vendor/superpowers/skills/subagent-driven-development/scripts/task-brief` | 增加一条：`##` 级标题结束当前任务块 | 允许 `## Phase` 与尾部章节存在，而不把下一阶段/依赖图带进当前任务 brief |
| `skills/speckit-tasks/SKILL.md` | 由 checklist 格式改为 `### Task <N>:` plan-block 格式，并增加 `mode:s5-lite` | `task-brief` 只认 `Task <整数>` 标题；S5-lite 允许小改动在缺少 spec/plan 时直接生成单任务计划 |
| `templates/tasks-template.md` | 新增 | 通过 spec-kit 的 `.specify/templates/overrides/` 优先级 1 覆盖上游模板 |

**快照信息**（`[事实]` 入库时记录，升级时请一并更新）：

- superpowers：Codex 插件 `superpowers@openai-api-curated`，插件版本 `6.3.0`，缓存目录版本号 `0722921d`
  （**未打包 `systematic-debugging`**：debug 槽只留 `ce-debug`）
- compound-engineering：Codex 插件 `compound-engineering@compound-engineering-plugin`，版本 `3.30.5`
- 快照时间：2026-10-16

> 副本会**过期**——上游更新不会自动流进来。要更新，请重新从插件缓存或上游仓库拷贝对应技能目录，
> 并同步上面这行版本信息。这是"自带技能"换来的可移植性所付的代价；不想要这份维护成本就用 #5（零复制）。
