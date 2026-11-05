---
name: fw-brainstorm
description: 阶段 S1（v0.3 起为工作流第一个 stage）。写代码前的苏格拉底式头脑风暴，产出 design.md；UI/交互 feature 可选产出轻量可交互原型。无前置依赖。触发词：头脑风暴、brainstorm。
---

# fw-brainstorm — 头脑风暴（S1）

> v0.3：brainstorm 提前为工作流第一步，其产出（design.md）是 constitution 起草的事实依据——章程不再凭空写技术栈与参数。

## 流程（移植 superpowers brainstorming 方法）

### 0. Office-Hours 前菜（借 gstack 六问，轻量）

在深入设计前，先用 6 个强制问题校准产品意图：

1. 你在做什么？用一句话说给外行听
2. 用户是谁？最痛的那个人每天的工作流是什么样？
3. 现在（没有这个东西时）他们怎么凑合？凑合的代价？
4. 为什么是现在做？为什么由你做？
5. 最小可用的第一刀切在哪里？
6. 怎么知道它成了？（成功信号）

> 已有明确需求文档时，此步可与用户确认后跳过——但必须留痕在 design.md 的「意图校准」节。

### 1. 苏格拉底式探索（superpowers 方法）

- 一次只问一个问题，优先问**意图**（why）而非实现（how）
- 每个设计选项给出 2-3 个备选及权衡，禁止只提单方案
- 对模糊表述（"快一点"、"简单点"）追问可度量定义
- 探索硬件约束：DUT 形态、串口/接口、时序要求、资源上限——这些后续 verify 阶段要用

### 2. 设计文档产出

写 `specs/<feature>/design.md`，结构：

```markdown
# Design: <主题>
## 意图校准（office-hours 六问摘要）
## 核心问题与目标
## 方案备选与权衡（≥2 个，含取舍理由与推荐）
## 关键决策记录（每条：决策 + 依据 + 被否选项）
## 硬件/环境约束（若有：DUT、接口、时序）
## 未决问题（移交 specify 处理）
```

### 3. 可交互原型（可选，仅当 design.md 已能确定交互流程主线时）

若 feature 涉及 UI 或用户交互路径，且 brainstorm 阶段已对交互主线有足够把握，可提前生成轻量原型草稿到 `specs/<feature>/prototype/`（HTML 单页 / CLI 交互脚本，mock 数据驱动）。把握不足时跳过，原型在 S3 specify 阶段强制产出（见 fw-specify）。

### 4. 自审（不派 subagent，本技能内完成）

对照 design.md 逐项自问：每个决策是否有依据？是否有未列出的第三选项？约束是否可测？未决问题是否已全部显式列出？

## 完成标志

design.md 产出且无空白章节占位。下一步：fw-router 触发 P1（H-PREVIEW，Human 裁决方向），P1 continue 后进入 S2 constitution。
