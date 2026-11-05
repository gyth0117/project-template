# Universal Workflow

通用规格驱动开发工作流：**spec-kit 出骨架 · superpowers 出纪律 · gstack 出角色 · CE 出复利**，由统一的**四级门禁协议**贯穿全程，面向 TRAE 平台（`.trae/skills/` 布局）。

通用核心不含任何领域内容；领域特化（硬件/自动化测试等）通过 **profile 扩展包**按需激活——纯软件项目直接跑通用核心；硬件项目激活 `hw-test` profile 后获得 DUT 验证治理能力。

## 工作流总览

```
S1 brainstorming → P1 预览 → S2 constitution → G1 对抗审查 → P2 预览 → G2 宪章缺口复查(章程最后修订窗口)
→ S3 specify(含可交互原型) → P3 预览(原型亲手操作) → G3 共签(AI+Human)
→ S4 plan → P4 预览 → G4 对抗 panel → S5 tasks → P5 预览 → G5 对抗审查
→ S6 implement(SDD) → G6 对抗审查
→ S7 verify(regression→report；profile 可追加步骤，如 hw-test 的 DUT 整机试跑)
→ S8 compound(知识回流)
```

- **S** = Stage（阶段，产物生成）
- **G** = Gate（门禁，见 [gates.md](gates.md)）
- **P** = H-PREVIEW（Human 预览点，continue/revise/reject，见 gates.md §H-PREVIEW）

| 门禁 | 协议 | 签名方 |
|------|------|--------|
| P1~P5（各阶段产物预览） | H-PREVIEW（Human 预览） | Human 裁决（continue/revise/reject） |
| G1/G2/G4/G5/G6, G7.regression 测试有效性审查 | G-ADV（AI 对抗） | AI 单签 |
| G3（review specify）及 profile 注册的共签门禁（如 hw-test 的 G7.dut DUT verify） | G-SIGN（共签） | AI + Human |
| G7.report 交付件（TEST-REPORT.md） | G-HUM（交付件审查） | Human 单签 |

状态机定义见 [WF.md](WF.md)——这是 `uw-router` 的路由依据。

## 双模式：通用核心 + profile 扩展

| 项目类型 | 激活方式 | 行为 |
|---------|---------|------|
| 纯软件 | `active_profiles: []` | 仅通用核心（S7 两步：regression → report） |
| 硬件/自动化测试 | `active_profiles: [hw-test]` | 核心 + verify-layer:dut 验证层（场景化用例随模块组 S6 分支执行、整机全集 S7.dut 复跑 + Human 实机操作验收共签）、hw-adjacent 三类模块治理（direct/stateful/long-running，冻结前场景化 DUT 验证，direct 类另须 probe 冒烟）、真机安全风险确认白名单、DUT 串口驱动脚本 |

profile 机制（manifest schema、合并语义四铁律、编写新 profile 指南）的权威规范见 [profiles/README.md](profiles/README.md)。安装后未写激活声明时，`uw-router` 首跑会询问并写入 `.fusion/profile.yaml`（只问一次）。

## 目录结构

```
universal-workflow/
├── WF.md                    # 状态机定义（路由依据，去领域化 + 显式扩展点）
├── gates.md                 # 四级门禁协议规范（H-PREVIEW / G-ADV / G-SIGN / G-HUM）
├── profiles/                # profile 机制 + 领域扩展包
│   ├── README.md            # 机制权威规范（manifest schema / 合并语义）
│   └── hw-test/             # 硬件/自动化测试 profile（首个实例）
│       ├── manifest.yaml    # 扩展索引（词表/状态机增量 + 扩展文档路径）
│       ├── agents/          # dut-verify-witness（S7.dut 共签见证）
│       ├── scripts/dut/     # DUT 串口驱动（探测/控制台/测试执行）
│       └── docs/            # stages/ gates/ references/ 扩展文档
├── skills/                  # 9 个技能（TRAE skills 布局，uw-* 前缀）
│   ├── uw-router/           # 总路由：读 WF.md + profile.yaml 构造合并视图并调度（含决策分层守门）
│   ├── uw-brainstorm/       # S1 头脑风暴（工作流起点）
│   ├── uw-constitution/     # S2+G1+G2 宪章闭环（G1 4/3 审查改写，G2 2/1 形式校验+兜底）
│   ├── uw-specify/          # S3+P3+G3 规格生成（含可交互原型）与共签
│   ├── uw-plan/             # S4+G4 计划与对抗 panel（ARCH/PERF/SEC/DATA）
│   ├── uw-tasks/            # S5+G5 任务清单
│   ├── uw-implement/        # S6+G6 逐模块小循环（TDD + scoped 审查 + 模块冻结）
│   ├── uw-verify/           # S7 系统级验证（核心两步 + profile 追加步）
│   └── uw-compound/         # S8 知识固化
├── agents/                  # 7 个对抗/共签 subagent 定义
├── templates/               # artifact 模板（含 sign_off frontmatter）
├── install.ps1              # 安装器
├── LICENSE                  # 本仓库 MIT
└── THIRD-PARTY-NOTICES.md   # 上游 MIT 声明（随安装流转到目标项目）
```

## 快速开始（TRAE）

### 方式 A：install.ps1

```powershell
./install.ps1 -Target <项目路径>                     # 核心 + 全部 profile，不写 profile.yaml（首跑询问）
./install.ps1 -Target <项目路径> -Profiles hw-test   # 核心 + hw-test + 写入激活配置
./install.ps1 -Target <项目路径> -Profiles none      # 仅核心 + 空激活配置
```

安装内容：`skills/*`→`.trae/skills/`；`agents/ templates/ WF.md gates.md LICENSE THIRD-PARTY-NOTICES.md`→`.fusion/`；`profiles/`→`.fusion/profiles/`（含机制规范 README.md）。目标已存在 `profile.yaml` 且未加 `-Force` 时不覆盖；自动清理 `__pycache__`。

### 方式 B：手工复制

纯软件项目：

```powershell
# ① 清编译缓存（避免带入目标项目）
Get-ChildItem universal-workflow -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
# ② 核心文件
New-Item -ItemType Directory -Force <你的项目>/.fusion, <你的项目>/.fusion/profiles, <你的项目>/.trae/skills | Out-Null
Copy-Item -Recurse universal-workflow/skills/* <你的项目>/.trae/skills/
Copy-Item -Recurse universal-workflow/agents, universal-workflow/templates <你的项目>/.fusion/
Copy-Item universal-workflow/WF.md, universal-workflow/gates.md, universal-workflow/LICENSE, universal-workflow/THIRD-PARTY-NOTICES.md <你的项目>/.fusion/
Copy-Item universal-workflow/profiles/README.md <你的项目>/.fusion/profiles/
# ③ 空激活配置
Set-Content <你的项目>/.fusion/profile.yaml "active_profiles: []"
```

硬件/自动化测试项目（在纯软件安装的 ①② 基础上，替换 ③）：

```powershell
Copy-Item -Recurse universal-workflow/profiles/hw-test <你的项目>/.fusion/profiles/
Set-Content <你的项目>/.fusion/profile.yaml "active_profiles: [hw-test]"
```

### 启动

在 TRAE 中说「启动 universal workflow」→ 触发 `uw-router`，从 S1 开始（已有 `.fusion-state.yaml` 则按状态续跑）。

## 产物布局（目标项目内）

```
specs/<###-feature>/
├── constitution.md          # 项目级（仓库根 constitution.md）
├── design.md                # S1 产出
├── spec.md                  # S3 产出（P3 预览 + G3 双签）
├── prototype/               # S3 产出（可交互原型：UI=单页 HTML / 非 UI=CLI 脚本）
├── plan.md                  # S4 产出
├── tasks.md                 # S5 产出
├── test-report/             # S7 report 交付件（Human 审查对象）
│   └── TEST-REPORT.md
├── dut-evidence/            # （仅 hw-test profile）S6 场景化 + S7.dut 整机证据包（共签对象）
└── reviews/                 # 各门禁审查报告
solutions/                   # S8 知识沉淀（所有门禁自动检索）
```

## 上游来源与致谢

本工作流融合并改造了以下开源项目的理念与方法，各上游均为 **MIT License**（版权声明与许可证全文见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)，该文件随安装复制到目标项目 `.fusion/`）：

| 来源 | License | 借用内容 |
|------|---------|---------|
| [github/spec-kit](https://github.com/github/spec-kit) | MIT | artifact 模板体系、constitution/spec/plan/tasks 流程骨架、bug 修复流水线 |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | brainstorming 方法、SDD（implementer/reviewer/re-review）、TDD、verification-before-completion |
| [garrytan/gstack](https://github.com/garrytan/gstack) | MIT | plan-review persona（ARCH/PERF/SEC/DATA 四透镜）、careful/freeze 护栏语义、真机 QA 守护进程模式（经 hw-test profile 改造为 DUT 驱动） |
| [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin) | MIT | 对抗审查 persona 池、ce-compound 知识固化、learnings-researcher |

开发期的本地分析副本位于同级 `../repos/`，不随本仓库分发，亦非运行依赖。

## 版本

2.0.0 — 移植 fusion-workflow v0.3.0 变更集：①S1/S2 调换（brainstorm 先行，章程基于 design.md 起草）②章程极简化（内容范围纪律，技术参数下沉 spec.md 参数冻结表）③新增 H-PREVIEW 协议（P1~P5 阶段预览点，continue/revise/reject）④决策分层 + 提问白名单（核心 5 类 + profile `ask_whitelist_append` 扩展）⑤ui-facing 核心标注（G6.m Human demo 验收）+ AC `modules` 字段（S3 语义化占位、S4 回填）⑥hw-test 场景化 DUT 验证（随模块组 S6 分支执行）⑦S3 可交互原型强制产出（`prototype/`）⑧hw-test S7.dut Human 实机操作验收共签；G2 预算降为 2/1（形式校验+兜底）；hw-adjacent 扩展为三类（direct/stateful/long-running）。**与 1.x 状态文件不兼容**（stage 编号语义变更）。

1.1.0 — 新增 `uw-handoff` 会话交接技能（移植 CE ce-handoff）：create 不可变快照（托管临时存储/用户指定目的地）+ resume 定向恢复（显式来源/发现/有界读取，恢复前必须停下等用户确认）。

1.0.0 — 源自 fusion-workflow v0.2.0 通用化重构：领域特化内容（DUT 串口驱动、hw-adjacent 治理、S7.dut 门禁）移入 `profiles/hw-test/` 扩展包，机制全量保留（S1-S8 状态机、三级门禁、预算与终轮 critical-only、强制升级、pending_notes、learnings_hook、模块冻结/mini-cycle、章程冻结、失败路径）。
