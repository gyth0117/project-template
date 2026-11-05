# Spec Kit（GitHub 官方，Codex 入口）

本目录是 **github/spec-kit（快照 1.2.1.dev0）** 的安装器载荷仓库，不是项目骨架。
它是一套**规格驱动开发工具链**：`specify` CLI 把 `/speckit-*` 技能（章程 → 规格 → 计划 →
任务 → 实现 → 收敛）装进目标项目，之后由 coding agent 在对话里逐步驱动。

工程细节以 `README.md` 为准。

## 硬性规则

1. **`upstream/` 是上游快照，不要手改**：它是重建 CLI 的源（版本固定、可离线构建），
   局部改动会在下次同步时丢失。要定制行为用上游的 preset / project-local override。
2. **升级只能整目录替换 `upstream/`**，换完在 `README.md`「上游来源」里更新 commit 与版本。
3. **本模板是安装式**：对已有目标项目跑 `install.ps1` + `specify init`，
   不是拷走当新工程骨架（拷贝式见 `#1 circuit-generation-template`）。
4. **两套工作流别混用**：本模板装的是上游英文 SDD 技能；`.trae/skills/uw-*`、`fw-*`（#2/#3）
   是另一套中文门禁流程。同一个 feature 只选一套，别让两边同时写状态文件。

## 部署到新项目（不要直接改本模板）

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\spec-kit-template'

& "$tpl\install.ps1"                                            # 只装 CLI（快照源）
& "$tpl\install.ps1" -FromPyPI                                  # 装上游最新发布版
& "$tpl\install.ps1" -Target D:\projects\my_proj -Integration codex
& "$tpl\install.ps1" -Target D:\projects\my_proj -Integration claude
```

装完后目标项目布局：

```
<Target>/.specify/                   # 模板、脚本、章程、工作流、集成状态
<Target>/.agents/skills/speckit-*/   # --integration codex（本机实测路径）
```

## Codex 使用注意

- 上游文档与示例默认面向 GitHub Copilot；Codex 用
  `--integration codex --integration-options="--skills"`，技能落到
  `<Target>/.agents/skills/speckit-*/`，Codex 可直接加载。
- 其他集成 key 与其产物目录由 `specify check` 列出；`--integration` 的取值以 CLI 为准，不要凭记忆写。
- 目标项目产出的 `specs/`、`.specify/` 属于**目标项目**，不要复制回本模板。
- `install.ps1` 会用 `uv tool install --force` 覆盖已装的 `specify` CLI；有自制补丁时先备份。

## 关联

- `universal-workflow-template`（#2）的 README 已把 spec-kit 列为上游来源之一（artifact 模板体系、
  constitution/spec/plan/tasks 骨架、bug 流水线），但它自研了四级门禁与 profile。
- 选型：要**上游原版 / 多 agent / 生态与上游升级** -> 本模板；要**中文门禁 + profile/DUT 治理** -> #2/#3。
