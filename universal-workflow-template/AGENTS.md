# Universal Workflow（Codex 入口）

本目录是 **universal-workflow v2.0.0** 的安装器载荷仓库，不是项目骨架。
它是一套**规格驱动开发工作流**：S1 brainstorming → S2 constitution → S3 specify →
S4 plan → S5 tasks → S6 implement → S7 verify → S8 compound，
中间穿 P1~P5 人工预览点与 G1~G7 门禁。

工程细节以 `README.md` 为准；状态机以 `WF.md` 为准；门禁以 `gates.md` 为准。

## 硬性规则

1. **任何工作流请求先进路由**：用户说"启动 / 继续 / 跳到某阶段 / 看状态 / 启停 profile /
   交接会话"时，先读 `skills/uw-router/SKILL.md`，再由它按 `WF.md` +
   `.fusion/profile.yaml` 构造合并视图后调度。**禁止绕过路由直接跑某个阶段。**
2. **门禁 reviewer 用全新上下文子代理**：派发时必须把 `.fusion/agents/<reviewer>.md`
   的定义**完整内联**进 prompt，不带主对话历史；reviewer 只读不写。
3. **前置门禁未签不动下游**：`sign_off` 校验不满足时禁止进入下一节点。
4. **需要用户决策时停下等回复**（见 `gates.md` §用户裁决协议），不要替用户拍板。
5. **决策分层 + 提问白名单**：只问核心允许的几类问题，其余自行按证据推进。

## 部署到新项目（不要直接改本模板）

```powershell
# 纯软件项目（仅通用核心）
.\install.ps1 -Target D:\projects\my_proj -Profiles none

# 硬件 / 自动化测试项目（核心 + hw-test profile，含 DUT 串口验证）
.\install.ps1 -Target D:\projects\my_proj -Profiles hw-test

# 不指定 -Profiles：装全部 profile，不写 profile.yaml，uw-router 首跑时再问
.\install.ps1 -Target D:\projects\my_proj
```

安装后的目标项目布局：

```
<Target>/.trae/skills/uw-*/          # 10 个技能（uw-router + 8 阶段 + uw-handoff）
<Target>/.fusion/WF.md, gates.md     # 状态机 + 门禁规范
<Target>/.fusion/agents/*.md         # 7 个对抗/共签 subagent 定义
<Target>/.fusion/templates/*.md      # artifact 模板
<Target>/.fusion/profiles/           # profile 机制规范 + 已选扩展包
<Target>/.fusion/profile.yaml        # 激活声明（active_profiles）
<Target>/specs/<###-feature>/        # 各 feature 产物 + .fusion-state.yaml
<Target>/solutions/                  # S8 知识沉淀
```

`install.ps1` 会跳过已存在的 `profile.yaml`（除非 `-Force`），并自动清理 `__pycache__`。

## Codex 使用注意

⚠ 上游是 **TRAE 布局**（`.trae/skills/`）。Codex 不会自动加载 `.trae/skills/`，因此：

- 在装了本工作流的项目里，Codex 要驱动流程时**手动读** `<Target>/.fusion/WF.md`
  与对应的 `skills/uw-*/SKILL.md`（或项目内 `.trae/skills/uw-*/SKILL.md`），
  按 `uw-router` 的规则执行；不要凭记忆复述流程。
- 目标项目根建议放一份 AGENTS.md，写上"任何 universal workflow 请求先加载 uw-router"，
  否则 Codex 不知道要去读这些文件。

## 关联

- 与 `fusion-workflow-template` 同源：fusion 是**硬件内置版**（v0.3），本模板是它的
  **去领域化 + profile 扩展版**（v2.0.0）。新项目默认用本模板。
- 平台变体 `universal-workflow-copilot` / `universal-workflow-zcode` 未入库，且相对本版本偏旧。
