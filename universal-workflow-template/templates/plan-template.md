<!-- 模板骨架源自 github/spec-kit（MIT License），经 universal-workflow 改造 -->
---
sign_off:
  gate: review-plan
  protocol: G-ADV
  ai:
    verdict: pending
    reviewer: adversarial-plan-panel
    rounds: 0
    findings_ref:
    signed_at:
---

# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: spec.md（G3 已双签）

## Summary

[从 spec 提取主要需求 + 技术路线]

## Technical Context

**Language/Version**: | **Primary Dependencies**: | **Storage**: 
**Testing**: | **Target Platform**: | **Performance Goals**: | **Constraints**: | **Scale**:

## Constitution Check

*GATE: 每条 NON-NEGOTIABLE 逐条核对，violation 必须进下表*

## Project Structure

```text
src/...
tests/
├── unit/       # S6.m 各模块单测
└── mock/       # S6.m 模块集成/mock（与 unit 同仓时注明划分）
```

**Structure Decision**: [选择依据]

## 模块分层 DAG 与接口契约（必填；G4 通过即冻结）

```text
L1 基础/适配:   [module-a]
L2 协议/解析:   [module-b] (depends: module-a)
L3 域逻辑:      [module-c] [module-d] (depends: ...)
L4 编排:        [module-e] (depends: b,c,d)
L5 入口/UI:     [module-f] (depends: e)
```

| 模块 | 层 | 标注 | 依赖 | 公共 API（签名） | 错误/异常契约 | AC 映射 |
|------|----|------|------|------------------|---------------|---------|
| [id] | L1 | — | — | [def fn(...)-> ...] | [异常类型+语义] | AC-x |
| [id] | L5 | ui-facing | e | [...] | [...] | AC-y |

<!-- DAG 必须无环、无孤儿；拓扑序 = S6 自底向上开发序 -->
<!-- 标注列：按合并视图 module_annotation 词表。核心词表 ui-facing = 直接与用户交互的模块（G6.m merge 前须 Human demo 验收）；profile 追加词表（如 hw-adjacent）按其扩展文档标注。漏标 = G4 Critical -->
<!-- 接口契约 = G6.m 审查基准，此处缺项 = G4 Critical -->

## 关键决策记录（必填）

<!-- 承接 design.md 关键决策，补充技术层决策。P1~P3 preview 中 Human 提出但未采纳的技术意见必须收录（含未采纳理由）。空缺 = G4 Critical -->

| # | 决策 | 依据 | 被否选项 / 未采纳意见 |
|---|------|------|----------------------|
| D1 | [决策] | [依据] | [被否选项及理由] |

## 分层测试策略（必填，S7 执行依据）

| AC | verify-layer | 关联模块 | 测试基建 | 执行环境 | 备注 |
|----|--------------|---------|---------|---------|------|
| AC-1 | mock | M1 | [框架/文件] | 本地/CI | |
| AC-2 | unit | M1, M3 | [框架/文件] | 本地/CI | |

<!-- 覆盖矩阵必须与 spec.md 全部 AC 对齐，此处遗漏 = G4 Critical；关联模块列与 spec.md AC modules 字段一致；profile 追加验证层的 AC 按其扩展文档要求补行 -->

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
