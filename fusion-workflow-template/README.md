# Fusion Workflow

四仓库融合的规格驱动开发工作流：**spec-kit 出骨架 · superpowers 出纪律 · gstack 出角色 · CE 出复利**，由统一的**三级门禁协议**贯穿全程，首期面向 TRAE 平台（`.trae/skills/` 布局）。

## 工作流总览

```
S1 constitution → G1 对抗审查 → S2 brainstorming → G2 宪章缺口复查(章程最后修订窗口) 
→ S3 specify → G3 共签(AI+Human) → S4 plan → G4 对抗 panel 
→ S5 tasks → G5 对抗审查 → S6 implement(SDD) → G6 对抗审查 
→ S7 verify(mock→unit→DUT) → S8 compound(知识回流)
```

- **S** = Stage（阶段，产物生成）
- **G** = Gate（门禁，见 [gates.md](gates.md)）

| 门禁 | 协议 | 签名方 |
|------|------|--------|
| G1/G2/G4/G5/G6, mock 审查 | G-ADV（AI 对抗） | AI 单签 |
| G3（review specify）, DUT verify | G-SIGN（共签） | AI + Human |
| unit test 交付件 | G-HUM（交付件审查） | Human 单签 |

状态机定义见 [WF.md](WF.md)——这是 `fw-router` 的路由依据。

## 目录结构

```
fusion-workflow/
├── WF.md                    # 状态机定义（路由依据）
├── gates.md                 # 三级门禁协议规范
├── skills/                  # 8 个阶段技能（TRAE skills 布局）
│   ├── fw-router/           # 总路由：读 WF.md 判定阶段并调度
│   ├── fw-constitution/     # S1+G1+G2 宪章闭环（4 轮审查/3 次改写，终轮 critical-only）
│   ├── fw-brainstorm/       # S2 头脑风暴
│   ├── fw-specify/          # S3+G3 规格生成与共签
│   ├── fw-plan/             # S4+G4 计划与对抗 panel
│   ├── fw-tasks/            # S5+G5 任务清单
│   ├── fw-implement/        # S6+G6 子代理驱动实现
│   ├── fw-verify/           # S7 三模式验证
│   │   └── references/dut-driver.md
│   └── fw-compound/         # S8 知识固化
├── agents/                  # 8 个对抗/共签 subagent 定义
├── templates/               # artifact 模板（含 sign_off frontmatter）
└── scripts/dut/             # HW DUT 串口驱动（探测/控制台/测试执行）
```

## 快速开始（TRAE）

1. 将本仓库 `skills/*` 复制（或软链）到目标项目的 `.trae/skills/` 下：
   ```powershell
   Copy-Item -Recurse fusion-workflow/skills/* <你的项目>/.trae/skills/
   ```
2. 将 `agents/`、`templates/`、`scripts/` **以及 `WF.md`、`gates.md`** 复制到项目根 `.fusion/` 下（`fw-router` 会按此解析路径；**漏了 `WF.md`/`gates.md` 会直接路由失败**）。**先清掉本地编译缓存，避免把 `__pycache__` 带进目标项目**：
   ```powershell
   Get-ChildItem fusion-workflow -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
   New-Item -ItemType Directory -Force <你的项目>/.fusion | Out-Null
   Copy-Item -Recurse fusion-workflow/agents, fusion-workflow/templates, fusion-workflow/scripts <你的项目>/.fusion/
   Copy-Item fusion-workflow/WF.md, fusion-workflow/gates.md <你的项目>/.fusion/
   ```
3. 在 TRAE 中说「启动 fusion workflow」→ 触发 `fw-router`，从 S1 开始。

## 产物布局（目标项目内）

```
specs/<###-feature>/
├── constitution.md          # 项目级（仓库根 constitution.md）
├── design.md                # S2 产出
├── spec.md                  # S3 产出（G3 双签）
├── plan.md                  # S4 产出
├── tasks.md                 # S5 产出
├── test-report/             # S7 unit 交付件（Human 审查对象）
│   └── TEST-REPORT.md
├── dut-evidence/            # S7 DUT 证据包（共签对象）
└── reviews/                 # 各门禁审查报告
solutions/                   # S8 知识沉淀（所有门禁自动检索）
```

## 上游来源与致谢

| 来源 | 借用内容 |
|------|---------|
| [github/spec-kit](https://github.com/github/spec-kit) | artifact 模板体系、constitution/spec/plan/tasks 流程骨架、bug 修复流水线 |
| [obra/superpowers](https://github.com/obra/superpowers) | brainstorming 方法、SDD（implementer/reviewer/re-review）、TDD、verification-before-completion |
| [garrytan/gstack](https://github.com/garrytan/gstack) | plan-review persona（CEO/设计/工程/DX）、真机 QA 守护进程模式（改造为 DUT 驱动） |
| [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin) | 对抗审查 persona 池、ce-compound 知识固化、learnings-researcher |

本地分析副本位于 `../repos/`（仅作参考，非运行依赖）。

## 版本

0.1.0 — P1 骨架。路线：P1 骨架 → P2 门禁 → P3 验证层 → P4 复利层。
