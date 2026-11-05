---
name: uw-brainstorm
description: 阶段 S1。写代码前的苏格拉底式头脑风暴，产出 design.md。前置：无（工作流起点）。完成标志指向 P1 预览。来源：superpowers brainstorming + gstack office-hours 前菜。
---

# uw-brainstorm — 头脑风暴（S1）

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S1` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；领域专属的约束追问清单通常由此提供）。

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
- 探索领域约束：外部系统/设备、接口与时序、资源上限——这些后续 verify 阶段要用（领域专属追问清单由 profile 扩展文档提供）

### 2. 设计文档产出

写 `specs/<feature>/design.md`，结构：

```markdown
# Design: <主题>
## 意图校准（office-hours 六问摘要）
## 核心问题与目标
## 方案备选与权衡（≥2 个，含取舍理由与推荐）
## 关键决策记录（每条：决策 + 依据 + 被否选项）
## 环境与领域约束（若有：外部系统/设备、接口、时序、资源上限）
## 未决问题（移交 specify 处理）
```

### 3. 自审（不派 subagent，本技能内完成）

对照 design.md 逐项自问：每个决策是否有依据？是否有未列出的第三选项？约束是否可测？未决问题是否已全部显式列出？

## 完成标志

design.md 产出且无空白章节占位。下一步：uw-router 触发 **P1**（H-PREVIEW 预览，focus = 核心问题与目标 / 方案备选与权衡 / 关键决策记录 / 领域约束）。P1.continue 后进入 S2（章程起草，见 uw-constitution）。
