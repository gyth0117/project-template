# SDD 工作流（#6）— 自带技能版（可移植）

和 [#5](../sdd-workflow-template/README.md) 同一条流水线，**唯一区别是技能随模板走**：

> **spec-kit 出骨架 · superpowers 出纪律 · CE 出复利**

| | #5 零复制 | **#6 自带技能** |
|---|---|---|
| 技能来源 | 全局插件（`plugins/cache`） | 模板内 `vendor/`（27 个副本） |
| 换台机器 | 必须先装那两个插件 | 拷模板即可用，**不需要插件** |
| 上游更新 | 跟着插件自动更新 | 需要手动重新拷贝（会过期） |
| 冲突处理 | 插件 UI 里逐技能关（必做） | 没装插件就无需处理；装了才要关 |
| 维护成本 | 低 | 每次想跟上游就得手动同步 |

选 #5 除非你要**移植到没装插件的机器**；那就选 #6。

## 目录结构

```
sdd-workflow-portable-template/
├── WORKFLOW.md                    # 阶段契约（唯一权威；与 #5 同源，多一段"自带技能"说明）
├── skills/sdd-router/             # 总路由技能
├── vendor/                        # 自带技能副本（上游 MIT，随 LICENSE 一起）
│   ├── superpowers/skills/        # 13 个
│   └── compound-engineering/skills/  # 14 个
├── install.ps1                    # 安装器：vendor 技能 + router + 契约 -> 目标项目
├── THIRD-PARTY-NOTICES.md         # 上游声明 + 快照版本（随安装复制到 .sdd/）
├── AGENTS.md                      # Codex 入口
└── README.md
```

## 依赖

- **不需要** Codex 插件（这是本版存在的理由）
- 可选：`spec-kit-template`（#4）装出的 `specify` CLI —— 只有 `-SpecKit` 时需要（#4 自带源码快照，可离线构建）
- 目标项目应是 **git 仓库**（S6 隔离与 S12 收尾都依赖 git）

## 安装

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-portable-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit    # 额外装 .specify/ 骨架
& "$tpl\install.ps1" -Target D:\projects\my_proj -Force      # 覆盖同名技能（更新副本后用）
```

安装器会装 27 个自带技能 + `sdd-router`，并自动检测"这台机器有没有装那两个插件"：

- **没装**：无需任何额外操作，直接能用；
- **装了**：会提醒你去插件 UI 里关掉同槽技能（清单见 `WORKFLOW.md` §3.1），或整插件关掉。

`-SpecKit` 还会把 3 个与 superpowers 硬冲突的 spec-kit 技能移到 `.sdd/disabled-skills/`
（`speckit-implement` / `speckit-converge` / `speckit-taskstoissues`，不在技能根下→不加载，可恢复）。

## 用起来

在目标项目的 Codex 会话里说一次 **"走 SDD 流程"**，之后由 `sdd-router` 一步步调度：

```
S0 分流 → S1 澄清(P1 确认) → S2 章程 → S3 规格(P2) → S4 计划 → S5 任务(P3)
→ S6 worktree → S7 细化 → S8 执行(内含 TDD/评审/验证) → S12 收尾(人工选) → S13 沉淀
```

小改动不该跑全流程：`WORKFLOW.md` §4 给了判据，满足时直接跳到 S8，只跑执行→沉淀。

## 换电脑 / 换机器怎么移植

1. 拷整个 `sdd-workflow-portable-template/`（`vendor/` 一定要带上）到新机器
2. 目标项目 `git init`（如果不是仓库）
3. 跑 `install.ps1 -Target <项目>`；需要 spec-kit 骨架就先跑 #4 的安装器再加 `-SpecKit`

不依赖任何插件、不依赖 marketplace 配置——这是 #6 相对 #5 的全部价值。

## 已知边界

- **副本会过期**：`vendor/` 是 2026-10-16 的快照（superpowers 插件 `6.3.0` / CE `3.30.5`），
  上游改动不会自动进来。要更新就重新拷贝并同步 `THIRD-PARTY-NOTICES.md` 的版本行。
- **debug 槽只有一个 owner**：本版打包 `ce-debug`、**不打包 `systematic-debugging`**
  （与你在主机器上的选择一致）。代价是 superpowers 的 `using-superpowers` 内部那条
  "Fix this bug → systematic-debugging" 路由在本版悬空（不影响运行）。
- **技能描述有总预算**：Codex 的 `SkillMetadataBudget` 超预算会"整批丢弃技能描述"，
  本版 28 个技能已不算少，不要再往 `.agents/skills/` 加契约里没有的技能。
- **与 #5 同名同布局**：两者的 `.sdd/state.yaml` 与 `specs/` 结构一致，
  所以同一个项目**不要混用**两套安装器（契约会被覆盖，但不影响已产出的 specs）。

## 版本

- 1.0.0（2026-10-16 入库）：自带技能版，`vendor/` 含 superpowers 14 + CE 13
- 上游基线：superpowers 插件 `6.3.0`、compound-engineering `3.30.5`、spec-kit `1.2.1.dev0`（经 #4）
