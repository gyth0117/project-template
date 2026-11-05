# SDD 工作流（#6，自带技能版，Codex 入口）

本目录是 **spec-kit + superpowers + compound-engineering 三合一**工作流的**自带技能版**载荷，
不是项目骨架。与 #5 的唯一区别：**技能随模板走**（`vendor/` 27 个），因此不依赖 Codex 插件，
可以移植到没装这些插件的机器上。

工程细节以 `README.md` 为准；阶段契约以 `WORKFLOW.md` 为准。

## 硬性规则

1. **唯一入口是 router**：任何工作流请求先读 `skills/sdd-router/SKILL.md` + `WORKFLOW.md`，
   由它判定阶段并调度唯一 owner 技能。**禁止按记忆直接跑某个阶段的技能名。**
2. **同槽位技能唯一**：本版不带冲突技能（superpowers 13 + CE 14）；debug 槽只留 `ce-debug`，
   与本机上"关 `systematic-debugging`、留 `ce-debug`"的选择一致。
   若目标机器另外装了插件，按 `WORKFLOW.md` §3.1 在插件 UI 里关掉同槽技能，否则会有两份。
3. **不要只改目标项目不回流**：`vendor/` 是上游快照，改它等于 fork；真要改某个技能文本，
   改完要在 `THIRD-PARTY-NOTICES.md` 记一笔，并想好下次更新上游时怎么合并。
4. **一次一步**：除 S8 内部子循环外，不替用户连跑多阶段；P1/P2/P3/S12 是人工裁决点。
5. **升级要成对做**：更新 `vendor/` 的技能副本时，同时核对 `WORKFLOW.md` §2 引用的上游接缝
   （计划路径可覆盖、有 subagent 换 subagent-driven-development、worktree 优先原生工具）是否仍成立。

## 部署到新项目（不要直接改本模板）

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-portable-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj            # 自带技能 + 契约
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit   # 再装 .specify/ 骨架（需先装 #4 的 CLI）
& "$tpl\install.ps1" -Target D:\projects\my_proj -Force     # 覆盖同名技能（更新上游副本后用）
```

**换电脑时怎么用**：把整个 `sdd-workflow-portable-template/` 目录拷过去（含 `vendor/`），
先跑 #4 的 `install.ps1` 装出 `specify` CLI（#4 自带源码快照，可离线构建），
再跑本模板的 `install.ps1`。目标机器**不需要**装 superpowers / compound-engineering 插件。

安装后目标项目布局：

```
<Target>/.agents/skills/              # 27 个自带技能 + sdd-router
<Target>/.sdd/WORKFLOW.md             # 阶段契约（router 的依据）
<Target>/.sdd/THIRD-PARTY-NOTICES.md  # 上游 MIT 声明与快照版本
<Target>/.sdd/disabled-skills/        # -SpecKit 时移出的 speckit-implement/converge/taskstoissues
<Target>/AGENTS.md                    # 追加路由段落（幂等，标记 <!-- sdd-router:begin -->）
<Target>/specs/  solutions/           # 产物目录
<Target>/.specify/                    # 仅 -SpecKit 时存在
```

## Codex 使用注意

- 本版**不要求**插件启用；`.agents/skills` 是 Codex 识别的项目级能力位置
  （`exec-server` 的 `discoverV2/capability_locations`，与 `plugins/cache` 并列）。
- 技能描述有**总预算**（`SkillMetadataBudget`）：超预算会"整批丢弃技能描述"。
  本版 28 个技能已经不算少，不要再往 `.agents/skills/` 里加没在 `WORKFLOW.md` 出现的技能。
- 若这台机器装了那两个插件，同名技能会两份 → 按 §3.1 关插件里的，或整插件关掉。

## 关联

- `#5 sdd-workflow-template`：**零复制版**（技能全来自全局插件，永远跟上游更新，但依赖插件存在）。
  两者阶段表 / 接缝 / 判据 / 状态文件完全一致，**同一个 feature 只选一套**（产物布局相同，混用会串状态）。
- `#4 spec-kit-template`：提供 `specify` CLI 与 `.specify/` 骨架（`-SpecKit` 依赖它）。
- `#2`/`#3`：中文自研门禁版（S1-S8 + 四级/三级门禁 + profile），与本版状态文件互不兼容。
