---
sign_off:
  gate: review-specify
  protocol: G-SIGN
  ai:
    verdict: pending        # recommend-approve | recommend-revise
    reviewer: adversarial-spec-reviewer
    rounds: 0
    findings_ref:
    signed_at:
  human:
    verdict: pending        # approved | rejected | approved-with-comments
    name:
    comment:
    signed_at:
---

# Feature Specification: [FEATURE NAME]

**Feature Branch**: `[###-feature-name]` | **Created**: [DATE] | **Status**: Draft
**Input**: design.md（brainstorming 产物）+ 用户描述

## 参数冻结表（必填，v0.3；G3 双签冻结）

<!-- 凡本 feature 涉及的量化参数/技术栈/精度/默认值，一律集中在此表冻结。
     章程（constitution.md）不再承载这类内容；需求变更时修订本表即可，不触碰章程。
     表内每一项都必须可被至少一条 AC 或测试引用，孤儿参数 = G3 Critical。 -->

| 参数 | 值 | 类别 | 依据（design.md 决策/用户输入/仓库事实） | 关联 AC |
|------|-----|------|------------------------------------------|---------|
| 例：采样率 | 48000 Hz | 技术参数 | design.md 关键决策 D2 | AC-3 |
| 例：默认阈值 | 60.0 | 产品默认值 | 用户输入 2026-10-13 | AC-7 |
| 例：显示精度 | 1 位小数 | 交互参数 | design.md 方案权衡 B | AC-5 |
| 例：技术栈 | Python 3.12 + [框架] | 技术栈 | design.md 关键决策 D1 | — |

## User Scenarios & Testing（必填）

<!-- 按用户旅程排序，P1 最关键。每条故事独立可测：单实现该条即构成可用 MVP -->

### User Story 1 - [标题] (Priority: P1)

[用户旅程描述]

**Why this priority**: [价值说明]
**Independent Test**: [如何独立验证]

**Acceptance Scenarios**:

<!-- 每条 AC 必须标注 verify-layer 与 modules（关联模块，v0.3）——
     modules 字段是 S6 场景化 DUT 验证的依据：模块冻结前须跑完全部关联的 dut 层 AC。
     模块 id 与 plan.md 的模块 DAG 一致；spec 阶段模块未定时可先用功能域占位，G4 前由 plan 对齐回填 -->

1. **AC-1** *(verify-layer: mock, modules: [module-c])* — **Given** [初始态], **When** [动作], **Then** [可判定结果]
2. **AC-2** *(verify-layer: unit, modules: [module-c, module-d])* — **Given** ..., **When** ..., **Then** ...
3. **AC-3** *(verify-layer: dut, modules: [module-a, module-e])* — **Given** ..., **When** ..., **Then** [DUT 可观察判定信号: 串口输出/状态/时序]

### User Story N ...

### Edge Cases

- [边界条件] → 对应 AC-ID
- [错误场景: DUT 无响应/超时/断电恢复] → 对应 AC-ID

## Requirements（必填）

### Functional Requirements

- **FR-001**: 系统 MUST [具体能力]
- **FR-002**: ...

### Key Entities

- **[Entity]**: [含义与关键属性，不含实现]

## Success Criteria（必填，可度量）

- **SC-001**: [度量指标]

## Assumptions

- [假设 + 若假设不成立的后果]
