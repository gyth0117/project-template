# SDD 工作流（#5，Codex 入口）

本目录是 **spec-kit + superpowers + compound-engineering 三合一**工作流的安装器载荷，不是项目骨架。
它**零复制**：技能全部来自全局插件，本模板只提供路由与阶段契约，冲突靠插件 UI 逐技能关闭。

工程细节以 `README.md` 为准；阶段契约以 `WORKFLOW.md` 为准。

## 硬性规则

1. **唯一入口是 router**：任何工作流请求先读 `skills/sdd-router/SKILL.md` + `WORKFLOW.md`，
   由它判定阶段并调度唯一 owner 技能。**禁止按记忆直接跑某个阶段的技能名。**
2. **同槽位技能必须已关闭**：`WORKFLOW.md` §3 的关停清单是硬约束，要在插件 UI 里逐个关；
   尤其是 spec-kit 的 `speckit-implement` / `speckit-converge` 必须已移出 `.agents/skills/`。
3. **不要往模板里加技能副本**：本工作流的前提是"与上游一模一样的不复制"。
   只有真要**改**某个技能文本时，才在项目里放副本并关掉全局那份——那时要在 `WORKFLOW.md` 记一笔。
4. **一次一步**：除 S8 内部子循环外，不替用户连跑多阶段；P1/P2/P3/S12 是人工裁决点。
5. **升级插件后复核接缝**：`WORKFLOW.md` §2 引用了上游原文的具体接口（计划路径可覆盖、
   有 subagent 换 subagent-driven-development、worktree 优先原生工具），上游改版后要回去核对。

## 部署到新项目（不要直接改本模板）

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\sdd-workflow-template'

& "$tpl\install.ps1" -Target D:\projects\my_proj            # 路由 + 契约
& "$tpl\install.ps1" -Target D:\projects\my_proj -SpecKit   # 再装 .specify/ 骨架（需先装 #4 的 CLI）
```

安装后目标项目布局：

```
<Target>/.agents/skills/sdd-router/   # 唯一分发的技能
<Target>/.sdd/WORKFLOW.md             # 阶段契约（router 的依据）
<Target>/.sdd/disabled-skills/        # -SpecKit 时移出的 speckit-implement/converge/taskstoissues
<Target>/AGENTS.md                    # 追加路由段落（幂等，标记 <!-- sdd-router:begin -->）
<Target>/specs/  solutions/           # 产物目录
<Target>/.specify/                    # 仅 -SpecKit 时存在
```

## Codex 使用注意

- **全局插件必须启用**：零复制依赖 `superpowers@openai-api-curated` 与
  `compound-engineering@compound-engineering-plugin` 提供技能，安装器会检查并报错。
  注意**不要整插件关掉**这两个（那会让项目失去技能），要关的是 §3 清单里的**单个技能**。
- 技能开关只在**插件已启用**时才会出现在插件详情页——整插件关掉时看不到技能列表（我踩过这个坑）。
- 技能开关状态写在 `~/.codex/config.toml` 的 `[[skills.config]]` 块里
  （`name = "插件名:技能叶子名"` + `enabled = false`，例如 `mattpocock-skills:tdd`）；
  插件 UI 只是它的图形界面，配置是全局的，换机器后要重做一遍。
- `.agents/skills` 是 Codex 识别的能力位置（`exec-server` 的 `discoverV2/capability_locations`），
  与 `plugins/cache` 并列；但技能描述有**总预算**，超预算会整批丢弃描述，所以关停清单要执行到位。

## 关联

- `#4 spec-kit-template` 提供 `specify` CLI 与 `.specify/` 骨架（本模板 `-SpecKit` 依赖它）。
- `#2 universal-workflow-template` / `#3 fusion-workflow-template` 是同一思路的**中文自研门禁版**
  （S1-S8 + 四级/三级门禁 + profile），本模板是**上游原版 + 零复制调度**版。
  三者状态文件与产物布局互不兼容，同一个 feature 只选一套。
