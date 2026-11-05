<!-- 模板骨架源自 github/spec-kit（MIT License），经 universal-workflow 改造 -->
---
sign_off:
  gate: review-constitution
  protocol: G-ADV
  ai:
    verdict: pending
    reviewer: adversarial-constitution-reviewer
    rounds: 0
    findings_ref:
    signed_at:
---

# [PROJECT_NAME] Constitution

## Core Principles

### [PRINCIPLE_1_NAME]
<!-- 例：I. Library-First / 测试先行 / 安全优先 -->

[PRINCIPLE_1_DESCRIPTION]
<!-- 每条必须可判定违反与否。含 NON-NEGOTIABLE 标记的条目违反即 Critical -->

### [PRINCIPLE_N_NAME] ...

## Safety Guardrails（破坏性操作护栏，NON-NEGOTIABLE）

<!-- gstack careful 语义改写为章程条目；G1 审查对象 -->
- 执行 rm -rf / DROP TABLE / force-push / [项目特定破坏性操作] 前必须向用户确认
- [其他项目特定护栏]

## Edit Boundaries（目录编辑边界）

<!-- gstack freeze 语义改写；超出边界的编辑需显式豁免 -->
- 允许编辑：[src/, tests/, specs/]
- 禁止编辑：[.fusion/, solutions/（仅 uw-compound 可写）, ...]

## Governance

- 章程优先级高于一切其他实践文档
- **内容范围纪律**：章程只承载治理级内容（核心原则 / 安全护栏 / 编辑边界 / 治理规则）。具体技术参数、接口细节、实现选型、业务规则**下沉到 spec.md 参数冻结表**（见 uw-specify），不进章程
- 修订必须记录版本、日期、理由；章程修订仅限 G1（创建审查）与 G2（brainstorm 后缺口复查，标注 `[G2-AMEND <日期>]`，预算见 WF.md）两个窗口——**G2 通过后章程冻结**，后续门禁只审交付件合规性，章程变更只能由用户以 constitution-challenge 例外授权
- 所有门禁审查必须核对本文档合规性

**Version**: [SEMVER] | **Ratified**: [DATE] | **Last Amended**: [DATE]
