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
├── mock/       # S6.m 模块集成/mock（与 unit 同仓时注明划分）
└── dut/        # DUT 测试清单与驱动配置（S7.dut 层，不跑在 CI）
```

**Structure Decision**: [选择依据]

## 模块分层 DAG 与接口契约（必填，v0.2；G4 通过即冻结）

```text
L1 物理/驱动:   [module-a] ← hw-adjacent: direct
L2 协议/解析:   [module-b] (depends: module-a) ← hw-adjacent: stateful
L3 域逻辑:      [module-c] [module-d] (depends: ...)
L4 编排:        [module-e] (depends: b,c,d) ← hw-adjacent: long-running
L5 入口/UI:     [module-f] (depends: e) ← ui-facing
```

| 模块 | 层 | 依赖 | hw-adjacent | ui-facing | 公共 API（签名） | 错误/异常契约 | AC 映射 |
|------|----|------|-------------|-----------|------------------|---------------|---------|
| [id] | L1 | — | direct | no | [def fn(...)-> ...] | [异常类型+语义] | AC-x |

<!-- DAG 必须无环、无孤儿；拓扑序 = S6 自底向上开发序；
     hw-adjacent 标注（v0.3 三类，可多标）：
       direct       直接触碰硬件（串口/GPIO/传感器驱动/设备 IO）
       stateful     涉及硬件状态变化（热插拔/设备切换/连接恢复/断电重连）
       long-running 涉及长时运行/资源累积（内存/句柄/队列/后台线程）
     → 标注任一类的模块 S6.m 冻结前须跑完关联的全部 verify-layer:dut AC（场景化 DUT 验证）；
     ui-facing = yes 的模块 S6.m 冻结前须通过 Human demo 验收；
     接口契约 = G6.m 审查基准，此处缺项 = G4 Critical -->

## 分层测试策略（必填，S7 执行依据）

| AC | verify-layer | 关联模块 | 测试基建 | 执行环境 | 备注 |
|----|--------------|----------|---------|---------|------|
| AC-1 | mock | module-c | [框架/文件] | 本地/CI | |
| AC-2 | unit | module-c | [框架/文件] | 本地/CI | |
| AC-3 | dut | module-a, module-e | dut-testcases.yaml + scripts/dut/ | 真机 + 串口 | 判定信号: [串口输出/时序] |

<!-- 覆盖矩阵必须与 spec.md 全部 AC 对齐；关联模块必须与 spec.md AC 的 modules 字段一致；
     此处遗漏 = G4 Critical -->

## Key Decisions（关键决策记录，v0.3 强制）

<!-- 承接 design.md，补充 S4 及 S6 的技术层决策。格式：决策 + 依据 + 被否选项。
     S6 中新增的技术决策（实现路径/修复方案）在本节追加（mini-cycle 时同步更新）。
     H-PREVIEW 中 Human 提出的技术意见若未采纳，须在此注明取舍理由。 -->

| # | 决策 | 依据 | 被否选项 | 来源 |
|---|------|------|----------|------|
| D1 | [决策内容] | [依据] | [被否选项 + 理由] | design.md / S4 / S6.<module-id> |

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
