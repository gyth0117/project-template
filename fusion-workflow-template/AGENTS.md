# Fusion Workflow（Codex 入口）

本目录是 **fusion-workflow**（fw-router 自标 v0.3）的安装器载荷仓库，不是项目骨架。
它是一套**规格驱动开发工作流**：S1 constitution → S2 brainstorming → S3 specify →
S4 plan → S5 tasks → S6 implement → S7 verify → S8 compound，三级门禁贯穿全程。

工程细节以 `README.md` 为准；状态机以 `WF.md` 为准；门禁以 `gates.md` 为准。

> ⚠ 版本标注不一致（上游遗留，未擅自改）：`README.md` 写 0.1.0、git HEAD 是 v0.2.0、
> `skills/fw-router/SKILL.md` 自称 v0.3。以**实际技能文件内容**为准。

## 硬性规则

1. **任何工作流请求先进路由**：用户说"启动 / 继续 / 跳到某阶段 / 看状态"时，先读
   `skills/fw-router/SKILL.md`，由它按 `.fusion/WF.md` + `specs/<feature>/.fusion-state.yaml`
   判定节点后调度。**禁止绕过路由直接跑某个阶段。**
2. **门禁 reviewer 用全新上下文子代理**：派发时把 `.fusion/agents/<reviewer>.md`
   完整内联进 prompt，不带主对话历史；reviewer 只读不写。
3. **合并前查 `solutions/`**：每个门禁派发前先让 `learnings-researcher` 检索知识库。
4. **需要用户决策时停下等回复**（见 `gates.md` §用户裁决协议）。

## 部署到新项目（不要直接改本模板）

上游 README 的快速开始**漏拷了 `WF.md` 与 `gates.md`**（而 fw-router 必须读
`.fusion/WF.md` / `.fusion/gates.md`）。用下面这组完整命令：

```powershell
$src = 'D:\01_lixuan\01_AI\00_Project_Template\fusion-workflow-template'
$dst = 'D:\projects\my_proj'          # 目标项目（需已存在）

# ① 清理编译缓存，避免带入目标项目
Get-ChildItem $src -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force

# ② 技能 -> .trae/skills/
New-Item -ItemType Directory -Force "$dst\.trae\skills" | Out-Null
Copy-Item -Recurse "$src\skills\*" "$dst\.trae\skills\"

# ③ 工作流核心 -> .fusion/（注意 WF.md 与 gates.md 不能漏）
New-Item -ItemType Directory -Force "$dst\.fusion" | Out-Null
Copy-Item -Recurse "$src\agents","$src\templates","$src\scripts" "$dst\.fusion\"
Copy-Item "$src\WF.md","$src\gates.md" "$dst\.fusion\"
```

安装后的目标项目布局：

```
<Target>/.trae/skills/fw-*/          # 9 个技能（fw-router + 8 个阶段）
<Target>/.fusion/WF.md, gates.md     # 状态机 + 三级门禁规范
<Target>/.fusion/agents/*.md         # 8 个对抗/共签 subagent 定义
<Target>/.fusion/templates/*.md      # artifact 模板
<Target>/.fusion/scripts/dut/*.py    # DUT 串口驱动（探测/控制台/测试执行）
<Target>/specs/<###-feature>/        # 各 feature 产物 + .fusion-state.yaml
<Target>/solutions/                  # S8 知识沉淀
```

## Codex 使用注意

⚠ 上游是 **TRAE 布局**（`.trae/skills/`）。Codex 不会自动加载 `.trae/skills/`，因此：

- 在装了本工作流的项目里，Codex 要驱动流程时**手动读** `<Target>/.fusion/WF.md`
  与对应 `fw-*/SKILL.md`，按 `fw-router` 规则执行；不要凭记忆复述流程。
- 目标项目根建议放一份 AGENTS.md 写明"任何 fusion workflow 请求先加载 fw-router"。

## 关联

- 与 `universal-workflow-template` 同源：本模板是**硬件/DUT 内置的专用版**，
  universal 是其去领域化 + profile 扩展版（v2.0.0）。
- 真实落地案例：`D:\01_lixuan\01_AI\04_MIC_App`（用本工作流跑完
  `specs/001-pc-audio-analyzer` 全流程，含 reviews / dut-evidence / test-report）。
