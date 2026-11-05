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
<!-- 例：I. Library-First / 测试先行 / 硬件安全优先 / 决策分层 -->

[PRINCIPLE_1_DESCRIPTION]
<!-- 每条必须可判定违反与否。含 NON-NEGOTIABLE 标记的条目违反即 Critical。
     禁止写入具体数值/阈值/技术栈/显示精度——这类内容下沉 spec.md「参数冻结表」。
     判定准则：「需求变更时这条会不会跟着变？」会变的属于 spec，不变的才属于章程。 -->

### [PRINCIPLE_N_NAME] ...

## Safety Guardrails（破坏性操作护栏，NON-NEGOTIABLE）

<!-- gstack careful 语义改写为章程条目；G1 审查对象 -->
- 执行 rm -rf / DROP TABLE / force-push / 固件烧录 / DUT 断电重启 前必须向用户确认
- [其他项目特定护栏]

## Edit Boundaries（目录编辑边界）

<!-- gstack freeze 语义改写；超出边界的编辑需显式豁免 -->
- 允许编辑：[src/, tests/, specs/]
- 禁止编辑：[.fusion/, solutions/（仅 fw-compound 可写）, ...]

## Governance

- 章程优先级高于一切其他实践文档
- 修订必须记录版本、日期、理由；章程修订仅限 G1（创建审查）与 G2（缺口复查，标注 `[G2-AMEND <日期>]`，预算见 WF.md）两个窗口——**G2 通过后章程冻结**，后续门禁只审交付件合规性，章程变更只能由用户以 constitution-challenge 例外授权
- 所有门禁审查必须核对本文档合规性
- **内容范围纪律（v0.3）**：章程只含 Core Principles / Safety Guardrails / Edit Boundaries / Governance 四类内容；具体数值、技术栈、参数一律写入各 feature 的 spec.md「参数冻结表」，由 G3 双签冻结

**Version**: [SEMVER] | **Ratified**: [DATE] | **Last Amended**: [DATE]
