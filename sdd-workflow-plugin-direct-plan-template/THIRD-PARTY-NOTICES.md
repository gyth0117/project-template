# 第三方声明与本地修改（#11）

#11 **不内置** superpowers 或 compound-engineering 的技能源码。运行时使用本机已安装并启用的：

- `superpowers@openai-api-curated`（项目上游：obra/superpowers，MIT）
- `compound-engineering@compound-engineering-plugin`（项目上游：EveryInc/compound-engineering-plugin，MIT）

模板只在项目内覆盖 spec-kit 生成的两个项目级文件。

## 本版对 spec-kit 文件的本地修改

| 文件 | 修改 | 原因 |
|---|---|---|
| `skills/speckit-tasks/SKILL.md` | 由 checklist 输出改为连续 `### Task <N>:` plan-block 输出，并增加 `mode:s5-lite` | 让 `tasks.md` 直接成为执行计划；S5-lite 支持缺少 spec/plan 的小改动 |
| `templates/tasks-template.md` | 所有 `##` 段前置，任务块从 Task 1 连续到 EOF | 零复制环境不能修改全局 `task-brief`，连续任务块才能正确切分任务 |

上游来源：github/spec-kit（MIT），经 `#4 spec-kit-template` 安装。

## 快照基线

- spec-kit：`1.2.1.dev0`（经 #4）
- superpowers：本机插件 `superpowers@openai-api-curated`
- compound-engineering：`3.30.5`
- 记录日期：2026-11-26

插件技能会随上游更新，这是零复制的预期收益；升级后请按 `WORKFLOW.md` §2 复核接缝。
