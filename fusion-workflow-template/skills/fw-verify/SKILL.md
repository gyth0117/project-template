---
name: fw-verify
description: 阶段 S7。三步串行：regression（主线全量回归 + AI 对抗审查测试有效性）→ report（汇总 TEST-REPORT，Human 签发）→ HW DUT 整机试跑（AI 见证 + Human 真机操作验收共签）。模块级 mock/unit 已在 S6.m 分支完成，此处不重复首验。前置：G6.final 已放行。
---

# fw-verify — 系统级验证（S7）

> 模块级测试（单测/模块集成/mock）已在 S6.m 逐模块分支上完成并随模块冻结合入主线。S7 只做**系统级**验证：全量回归 → 汇总报告 → 整机 DUT 试跑。**串行：regression → report → dut，任一步失败走 bug 流水线后重入 regression。**

```
regression 通过 → report 交付件 Human 签发 → DUT 整机共签 → S7.passed
失败(spec-kit bug 流水线: bug.assess 定位 → bug.fix 修复 → bug.test 验证) → 重入 regression
缺陷若涉及冻结模块接口 → 回 S6 重开该模块 mini-cycle（gates.md §G6）
```

## 第一步 regression — 主线全量回归（G-ADV，预算 3）

1. 在合并后的主线执行**全部**测试（各模块 unit + 模块集成 + mock 套件），确认逐模块冻结后集成无回归
2. 全绿后派发对抗审查（agents/adversarial-code-reviewer.md 差分模式）：攻击**系统级测试有效性**——断言是否真的锁住 AC、mock 是否掩盖真实缺陷（对照 S6.m 已知掩蔽模式）、模块间接缝处有无漏测、verify-layer 标注项是否全部有用例
3. 通过 → 进入 report

## 第二步 report — 汇总测试报告（G-HUM：AI 备交付件，Human 唯一签发）

1. 按 `.fusion/templates/test-report-template.md` 汇总到 `specs/<feature>/test-report/`：

```
test-report/
├── TEST-REPORT.md    # Human 审查主对象（概要/覆盖矩阵/失败分析/已知限制/重点关注/checklist）
├── coverage.txt      # 覆盖率原始输出
└── results.json      # 机器可读结果（DUT 阶段引用）
```

2. 报告须汇总**两层证据**：各模块 S6.m 结果（G6.m 报告索引 + 模块测试结果）+ 本阶段系统回归结果
3. **覆盖矩阵强制对齐**：spec.md 每条 AC（按 verify-layer）必须映射到至少一个用例，无映射的 AC 在报告中显式标红
4. AskUserQuestion 呈递报告要点 → Human 审查 → `human.verdict` 回填

## 第三步 HW DUT 整机试跑（G-SIGN：AI 见证 + Human 真机操作验收共签）

全部模块合入主线后的**整机真机验收**——对应"全部模块开发完，连接硬件试跑一次，最后验收通过"。

1. **准备**：DUT 连接探测——运行 `.fusion/scripts/dut/dut_probe.py`（连接、波特率、固件版本核对；版本不匹配 fail-fast，禁止带错版本上机）
2. **执行**：`.fusion/scripts/dut/dut_test_runner.py` 按 DUT 测试清单跑全部 verify-layer:dut 的 AC（整机 TC 全集），证据按用例归档到 `specs/<feature>/dut-evidence/<case-id>/`（命令、响应、时间戳、原始串口日志、JSON 摘要）。常驻串口监控全程捕获，避免事后拼凑
3. **AI 见证**：派发 `.fusion/agents/dut-verify-witness.md`（全新上下文）逐条核对证据包：断言全 PASS / 无未解释的 error、panic、复位 / 时间戳连续 / 与 AC 判定信号一致 → AI 签名附证据索引
4. **Human 真机操作验收（v0.3）**：
   - 按 `templates/test-report-template.md` §Human 真机操作 checklist 生成本 feature 的操作清单——清单项来自 spec.md 中 verify-layer:dut 的 AC 与关键交互路径，逐条写明**非技术用户可照做**的操作步骤与预期体验
   - 用 AskUserQuestion 逐项呈递 checklist，请 Human **亲手在 DUT/整机**上完成操作并确认体验
   - Human 逐项确认后才可签名；任一项不满意 → reject 并附体验问题描述 → 走 bug 流水线（bug.assess 定位 → bug.fix → bug.test → 重入 regression）

实现细节（协议参数、超时重试、日志格式）见 [references/dut-driver.md](references/dut-driver.md)。

## 完成标志

三步全部通过：regression `ai.verdict == APPROVE`，report `human.verdict ∈ {approved, approved-with-comments}`，dut 双签有效（Human 签名前置条件：真机操作 checklist 逐项确认）。流转 S8。
