<!-- 模板骨架源自 github/spec-kit（MIT License），经 universal-workflow 改造 -->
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

## User Scenarios & Testing（必填）

<!-- 按用户旅程排序，P1 最关键。每条故事独立可测：单实现该条即构成可用 MVP -->

### User Story 1 - [标题] (Priority: P1)

[用户旅程描述]

**Why this priority**: [价值说明]
**Independent Test**: [如何独立验证]

**Acceptance Scenarios**:

1. **AC-1** *(verify-layer: mock, modules: [M1])* — **Given** [初始态], **When** [动作], **Then** [可判定结果]
2. **AC-2** *(verify-layer: unit, modules: [M1, M3])* — **Given** ..., **When** ..., **Then** ...
3. **AC-3** *(verify-layer: unit, modules: [M2])* — **Given** ..., **When** ..., **Then** ...

<!-- verify-layer 词表可由 profile 扩展；使用追加取值时，按对应扩展文档的书写要求标注 -->
<!-- modules 字段：S3 用语义化占位（如 [capture, analysis]），S4 plan 分配正式编号后回填 -->
<!-- verify-layer 为 profile 追加取值（如 dut）的 AC，缺 modules 字段 = G3 Critical -->

### User Story N ...

### Edge Cases

- [边界条件] → 对应 AC-ID
- [错误场景: 外部依赖无响应/超时/恢复] → 对应 AC-ID

## Requirements（必填）

### Functional Requirements

- **FR-001**: 系统 MUST [具体能力]
- **FR-002**: ...

### Key Entities

- **[Entity]**: [含义与关键属性，不含实现]

## 参数冻结表（必填）

<!-- 汇总本 spec 中全部具体技术参数。正文出现但本表未收录 = 孤儿参数 = G3 Critical -->

| 参数 | 取值 | 依据 | 影响范围 |
|------|------|------|---------|
| [例] 采集超时 | 5s | design.md §环境约束 | AC-1, AC-4 |
| [例] FFT 窗长 | 4096 | [ASSUMPTION] 行业惯例 | AC-2 |

## Success Criteria（必填，可度量）

- **SC-001**: [度量指标]

## Assumptions

- [假设 + 若假设不成立的后果]
