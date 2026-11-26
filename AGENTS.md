# 模板工程库（Codex 路由入口）

本目录 `D:\01_lixuan\01_AI\00_Project_Template` 是个人**模板工程库**：
每个模板占一个独立子目录，根目录只放索引和路由文件。

## 强制路由（先索引，后细节）

当用户提出"我要做一个 X""有没有现成模板""从模板建个新工程"之类的请求时：

1. **先读 `TEMPLATES.md`**（本目录下的索引），按 §2「按需求定位」匹配模板。
2. 命中后，**只读**该模板目录内的 `README.md`（必要时再读该模板的 `AGENTS.md`），
   不要为了判断去遍历所有模板的源码，避免无关上下文。
3. 匹配不到时，**明确告诉用户"当前没有匹配模板"**，并说明最接近的选项；
   不要把某个模板硬套到不适用的需求上。
4. 需要落地新工程时，按命中模板 README 的步骤**落地到新项目**，不要直接改模板本体：
   - **拷贝式模板**（如 `#1` 领域脚手架）：把模板目录拷成新工程目录，在副本里开发。
   - **安装式模板**：对**已有目标项目**运行模板自带安装器（或 README 里的拷贝命令）。
`#2`/`#3` 装成 `<项目>/.trae/skills/` + `<项目>/.fusion/`；`#5`/`#6`/`#9`/`#11` 装成
     `<项目>/.agents/skills/` + `<项目>/.sdd/`；`#4` 是装 `specify` CLI 的工具链模板。
5. 流程框架类模板有**强制路由**：任何相关工作流请求都要先加载其 router
   （`uw-router` / `fw-router` / `sdd-router`）并按其规则调度，禁止绕过路由直接跑某个阶段。
6. **落地 SDD 工作流（`#5`/`#6`/`#9`/`#11`）前先做一次环境检查**：看 `~/.codex/plugins/cache/` 下是否同时存在
   `openai-api-curated/superpowers/` 与 `compound-engineering-plugin/compound-engineering/`，
   且 `~/.codex/config.toml` 里对应 `[plugins."…"]` 的 `enabled` 不是 `false`。
**两者齐备 → 推荐 `#5`**（零复制，技能跟全局插件走）；如果同时要单计划则推荐 `#11`
（零复制 + `tasks.md` 直接执行）。**任一缺失 → 推荐 `#6`**（自带技能，可移植）；
要单计划则 `#9`。
`#9` 也是自带技能（环境结论同 `#6`），区别是删掉 S7 细化（原 S8 执行重编号为 S7）、
`tasks.md` 直接当执行计划；完整流程必须先 `install.ps1 -SpecKit` 且存在 `.specify/`，
否则不得启动 S1–S12；待实跑验证后再作为默认。
`#11` 是 `#5` 的零复制单计划版：插件已齐备时优先于 #5；它不复制插件技能，但必须关闭
`writing-plans`，并保持 `tasks.md` 的 `##` 段全部位于连续任务块之前。
7. **`#7 scripthub-template` 是技能载荷**（拷贝式）：落地 = 把 `SKILL.md` + `reference/` 拷到目标平台的
   技能目录；**不要装给 Codex**（会与 `#5`/`#6` 的技能互相命中）。驱动时以 `SKILL.md` 为入口，
   其中 §4 是私有协议 guideline 的唯一登记处。

## 维护约定

- **Git 版本管理（强制）**：新增或修改模板时，以一次完整、可验证的模板变更为单位管理版本；
  不使用定时任务制造空提交或半成品提交。完成验证后必须执行：
  1. 先看 `git status --short`，确认工作区没有无关改动；只暂存本次任务相关的文件。
  2. 用 `git diff --cached` 检查暂存内容；禁止提交 `.env`、密钥、日志、缓存、虚拟环境和本地产物。
  3. 提交信息使用 `template: add <模板名>` 或 `template: update <模板名> - <摘要>`；
     同步更新 `TEMPLATES.md` 时放入同一提交。
  4. 提交后推送到 `origin main`，并确认 `git status --short --branch` 显示与 `origin/main` 同步。
  5. 若提交或推送失败，不得声称完成；报告失败原因和本地提交号。
  除非用户当场明确要求不提交或推送，否则上述步骤属于模板变更完成的一部分。
- 新增/修改模板：先在模板子目录内改，再同步更新根目录 `TEMPLATES.md`。
- 模板子目录内不放 `.venv`、`__pycache__`、日志、密钥等本地产物。
- 根目录除 `AGENTS.md`、`TEMPLATES.md`、`docs/` 外，只放模板子目录。
- 持久沉淀分两处：`docs/solutions/<category>/` 存"已解决问题的经验"（YAML frontmatter 带
  module / problem_type / tags / applies_when），`docs/research/` 存对外部工具与生态的调研快照
  （frontmatter 带 `doc_type: research`、`snapshot_date`、`tags`，正文标注证据口径）。
  两处都按 frontmatter 的 `tags` 检索（小写、连字符），例如 `rg '^tags:.*kicad' docs/`；
  常用锚点 tags（新文档优先复用，避免同义词漂移）：kicad / eda / ai-agent / tool-evaluation /
  mcp / verification / windows。
  评估工具、写选型结论或排查同类问题时会用到。
