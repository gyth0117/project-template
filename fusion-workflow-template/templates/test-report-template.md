---
sign_off:
  gate: verify-unit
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

## 2. 覆盖矩阵（spec.md 每条 verify-layer:unit 的 AC → 用例）

| AC-ID | 用例 | 结果 | 覆盖说明 |
|-------|------|------|---------|
| AC-2 | tests/unit/test_x.py::test_y | PASS | 正常路径 + 边界 |
| AC-5 | ⚠️ 无映射 | — | **红标：无映射，需说明** |

## 3. 失败用例分析

- **[test_id]**: 现象 / 初步归因 / 影响 AC / 建议（修复 or 移交 bug 流水线）

（无失败则写"无"）

## 4. 已知限制与跳过项

- SKIP 用例逐条：跳过原因 / 风险 / 后续计划

## 5. 建议 Human 重点关注项

- [AI 生成：断言最薄弱的用例 / 边界覆盖可疑处 / 与 DUT 行为可能有差异的点]

## 6. Human 审查 Checklist

- [ ] 覆盖矩阵映射了全部 verify-layer:unit 的 AC（无红标或红标已解释）
- [ ] 边界与异常情况有用例（对照 spec.md Edge Cases）
- [ ] 断言质量：测试删掉实现会红（非恒真断言）
- [ ] 报告与代码/原始输出一致（抽查 coverage.txt / results.json）
- [ ] FAIL/SKIP 项处理决定明确

## 7. Human 真机操作 Checklist（v0.3，S7.dut 共签前置）

<!-- S7.dut 的 Human 签名以逐项亲手操作为前提。清单项来自 spec.md 中
     verify-layer:dut 的 AC 与关键交互路径。
     写作要求：操作步骤必须是「非技术用户也能照做」的描述——
     写「切换音频输入设备」而不是「调用 PortAudio set_device」；
     写「观察 SPL 读数是否流畅刷新」而不是「检查 ECharts series 更新频率」。 -->

| # | 操作步骤（Human 照做） | 预期体验（可观察、可判断） | 关联 AC | Human 确认 |
|---|------------------------|----------------------------|---------|------------|
| 1 | [例：拔掉 USB 麦克风再插回] | [例：3 秒内自动恢复采集，无报错弹窗] | AC-7.3 | ☐ |
| 2 | [例：连续运行 10 分钟观察内存占用] | [例：内存增长 < 5MB/min，无卡顿] | AC-7.8 | ☐ |
| 3 | ... | ... | ... | ☐ |

<!-- Human 逐项打勾后才可在 S7.dut 签名；任一项不满意即 reject 并附体验问题描述 -->

