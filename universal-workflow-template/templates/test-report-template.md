---
sign_off:
  gate: verify-report
  protocol: G-HUM
  human:                      # G-HUM: AI 无签名权
    verdict: pending          # approved | rejected | approved-with-comments
    name:
    comment:
    signed_at:
---

# TEST-REPORT: [FEATURE NAME]

**Date**: [DATE] | **Test Run**: [命令/环境] | **AI 只备件，不裁决**

## 1. 概要

| 指标 | 值 |
|------|-----|
| 用例总数 | N |
| PASS / FAIL / SKIP | N / N / N |
| 覆盖率（行/分支） | xx% / xx% |
| 对应 spec 版本 | [commit hash] |

## 2. 覆盖矩阵（spec.md 每条 AC → 用例）

| AC-ID | verify-layer | 用例 | 结果 | 覆盖说明 |
|-------|--------------|------|------|---------|
| AC-2 | unit | tests/unit/test_x.py::test_y | PASS | 正常路径 + 边界 |
| AC-5 | unit | ⚠️ 无映射 | — | **红标：无映射，需说明** |

## 3. 失败用例分析

- **[test_id]**: 现象 / 初步归因 / 影响 AC / 建议（修复 or 移交 bug 流水线）

（无失败则写"无"）

## 4. 已知限制与跳过项

- SKIP 用例逐条：跳过原因 / 风险 / 后续计划

## 5. 建议 Human 重点关注项

- [AI 生成：断言最薄弱的用例 / 边界覆盖可疑处 / 与真实环境行为可能有差异的点]

## 6. Human 审查 Checklist

- [ ] 覆盖矩阵映射了全部 AC（无红标或红标已解释）
- [ ] 边界与异常情况有用例（对照 spec.md Edge Cases）
- [ ] 断言质量：测试删掉实现会红（非恒真断言）
- [ ] 报告与代码/原始输出一致（抽查 coverage.txt / results.json）
- [ ] FAIL/SKIP 项处理决定明确

## 7. Human 实机操作 Checklist

<!-- 2.0 新增槽位。核心场景填"无"（纯软件 feature 无实机操作项）。
     profile 激活时由对应扩展文档填充（如 hw-test 填充真机操作 checklist，
     Human 签名前须亲手逐项操作确认——gates.md §G-SIGN 前置条件）。
     Human 操作中发现的问题记录为 finding，回 bug 流水线处理。 -->

无
