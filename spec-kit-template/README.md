# Spec Kit（GitHub 官方）

GitHub 官方的**规格驱动开发（SDD）工具链**：`specify` CLI 把一套「章程 → 规格 → 计划 → 任务 → 实现 → 收敛」
的 agent skills / 命令装进你的项目，再由你正在用的 coding agent（Codex / Claude Code / Copilot /
Cursor / Gemini / …）在对话里逐步驱动。

本目录是**安装式模板**：`upstream/` 是上游源码的**离线快照**（只保留构建所需子集），
`install.ps1` 用它装出 `specify` CLI，再由 CLI 把工作流装进目标项目。

> 与 `universal-workflow-template`（#2）/`fusion-workflow-template`（#3）的关系：本模板是**上游原版**；
#2/#3 借用了 spec-kit 的 artifact 模板体系与 SDD 骨架，但是**中文门禁改造版**（四级/三级门禁 + profile）。

## 适用与不适用

| 项 | 内容 |
|---|---|
| 适合 | 想用上游官方原版 SDD 流程（`/speckit-*`）；多 agent 切换（同一份规格换 agent 继续）；想要 extension / preset / bundle / workflow 生态；跟随上游升级 |
| 不适合 | 想要中文门禁工作流与 profile 机制（用 #2）；要 DUT 真机验证治理（用 #2 + `hw-test` 或 #3）；只是"帮我写个脚本" |

## 目录结构

```
spec-kit-template/
├── upstream/            # github/spec-kit 源码快照（构建所需子集，见「上游来源」）
│   ├── pyproject.toml   # specify-cli 打包定义：模板资产经 force-include 进 wheel，故 init 可离线
│   ├── src/specify_cli/ # CLI 源码
│   ├── templates/       # spec / plan / tasks / checklist / constitution 模板 + commands
│   ├── scripts/         # bash / powershell / python 辅助脚本
│   ├── extensions/ workflows/ presets/ bundles/   # 随 wheel 打包的扩展、工作流、预置、目录快照
│   └── README.md LICENSE
├── install.ps1          # 安装器：装 CLI（+ 可选初始化目标项目）
├── AGENTS.md            # Codex 入口
└── README.md
```

## 依赖

- Python **3.11+**（上游 `requires-python = ">=3.11"`；本机 3.14.3 实测可用）
- [uv](https://docs.astral.sh/uv/)（本机 0.11.29 实测可用）
- 一个受支持的 coding agent
- **首次装 CLI 需要网络**（拉 typer / pydantic 等依赖）；**装完后的 `specify init` 不需要网络**——
  模板资产已内嵌在 wheel 里（上游 pyproject 的 `force-include` 明确面向 air-gapped / 企业场景）

## 安装

### 方式 A：install.ps1

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\spec-kit-template'

& "$tpl\install.ps1"                                  # 只装 CLI（用上游快照，可离线构建）
& "$tpl\install.ps1" -FromPyPI                        # 改取上游最新发布版
& "$tpl\install.ps1" -Target D:\projects\my_proj -Integration codex
                                                      # 装 CLI + 在目标项目就地初始化
```

### 方式 B：手工（等价命令）

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\spec-kit-template'

# ① 装 CLI（离线快照源，固定版本）
uv tool install --force specify-cli --from "$tpl\upstream"
#    或取上游最新发布版：
# uv tool install --force specify-cli

# ② 装进目标项目（--here 就地初始化；非空目录需 --force）
cd D:\projects\my_proj
specify init --here --force --non-interactive --integration codex --integration-options="--skills"
```

免安装临时运行也可以（不落全局 shim）：

```powershell
uvx --from "$tpl\upstream" specify init --here --integration codex
```

## 目标项目内的布局

```
<Target>/.specify/
├── memory/constitution.md                     # 项目章程（/speckit-constitution 产出/更新）
├── templates/{spec,plan,tasks,checklist,constitution}-template.md
├── scripts/powershell|bash|python/            # 各阶段辅助脚本（由 --script sh|ps|py 决定）
├── workflows/speckit/workflow.yml             # 已装工作流（workflow-registry.json 登记）
├── integration.json / init-options.json       # 集成与脚本选择记录
└── integrations/*.manifest.json
<Target>/.agents/skills/speckit-*/             # 本机实测：--integration codex 装这里（9+ 个技能）
```

各 feature 的 `spec.md` / `plan.md` / `tasks.md` 由 `/speckit-*` 在对话中生成，不在初始化时预建。

## 常用命令

| 命令 | 用途 |
|---|---|
| `specify init <name> --integration <key>` | 新建并初始化项目；`--here` 就地初始化，`--force` 跳过非空确认 |
| `specify check` | 检查依赖工具与可用集成（列 integration key 从这里看） |
| `specify --version` / `specify version` | 版本与系统信息 |
| `specify self` | 检查 / 预演 / 就地升级 CLI 自身 |
| `specify extension add bug` | 装可选扩展（如 bug 修复 assess → fix → test 三步） |
| `specify preset add <id>` / `specify bundle add <id>` | 装预置 / 捆绑 |
| `specify workflow …` / `specify artifact …` | 运行工作流 / 排查某个命令或模板由哪一层提供 |
| `specify mcp` | 实验性 MCP server（stdio） |

技能装好后在 agent 对话里调用：`/speckit-constitution`（每项目一次）→
`/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`，
按需 `clarify` / `checklist` / `analyze`，最后 `converge` 直到报告 Converged。

## 上游来源

| 项 | 内容 |
|---|---|
| 仓库 | https://github.com/github/spec-kit |
| 快照 | commit `f6e72bc8523de8ec8368129cbdea78d45f27cef8`（2026-10-15），版本 `1.2.1.dev0`（main 分支） |
| 剔除内容 | `.git`、`docs/`、`media/`、`newsletters/`、`tests/`、`.github/`、`design/`、`examples/`、`integrations/`、`.devcontainer/`、`.specify/`（上游自身 dogfood 状态） |
| License | MIT（全文见 `upstream/LICENSE`） |
| 升级 | 重新克隆上游后整目录替换 `upstream/`；或直接用 `install.ps1 -FromPyPI` 覆盖为最新发布版 |

## 版本

- 模板：1.0.0（2026-10-16 入库）
- 内含上游快照：spec-kit `1.2.1.dev0`（main @ `f6e72bc`）
