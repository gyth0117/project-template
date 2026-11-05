---
name: uw-verify
description: 阶段 S7（系统级）。核心两步串行：regression（主线全量回归 + AI 对抗审查测试有效性）→ report（汇总 TEST-REPORT，Human 签发）；profile 可经 sequence_append 追加串行步骤（其执行要求见对应扩展文档）。模块级 mock/unit 已在 S6.m 分支完成，此处不重复首验。前置：G6.final 已放行。
---

# uw-verify — 系统级验证（S7）

> 模块级测试（单测/模块集成/mock）已在 S6.m 逐模块分支上完成并随模块冻结合入主线。S7 只做**系统级**验证：全量回归 → 汇总报告 →（profile 追加步骤，若有）。**串行：regression → report →（追加步骤），任一步失败走 bug 流水线后重入 regression。**

```
regression 通过 → report 交付件 Human 签发 →（profile 追加步骤，若有）→ S7.passed
失败(spec-kit bug 流水线: bug.assess 定位 → bug.fix 修复 → bug.test 验证) → 重入 regression
缺陷若涉及冻结模块接口 → 回 S6 重开该模块 mini-cycle（gates.md §G6）
```

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空：
- 按对应 manifest 的 `state_machine.stages.S7.sequence_append` 确定追加步骤（在 report 之后串行执行，各有 artifacts_append 产物与注册门禁）
- 按对应 manifest 的 `stage_extensions.S7` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；追加步骤的完整执行要求在扩展文档中定义）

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
└── results.json      # 机器可读结果（后续验证步骤引用）
```

2. 报告须汇总**两层证据**：各模块 S6.m 结果（G6.m 报告索引 + 模块测试结果）+ 本阶段系统回归结果
3. **覆盖矩阵强制对齐**：spec.md 每条 AC（按 verify-layer）必须映射到至少一个用例，无映射的 AC 在报告中显式标红
4. **（2.0）§7 Human 实机操作 Checklist 槽位**：test-report 模板末尾保留该槽位。核心场景下默认填"无"（纯软件 feature 无实机操作项）；profile 激活时由对应扩展文档填充（如 hw-test 填充真机操作 checklist——Human 签名前须亲手逐项操作确认，gates.md §G-SIGN 前置条件）
5. AskUserQuestion 呈递报告要点 → Human 审查 → `human.verdict` 回填

## profile 追加步骤（若有）

manifest 经 `sequence_append` 声明的步骤在 report 之后按声明顺序串行执行；每步的门禁（如 G-SIGN 共签）由 manifest 注册、uw-router 派发，执行细节见 `stage_extensions.S7` 扩展文档。任一步失败同样走 bug 流水线重入 regression。

## 完成标志

核心两步（regression `ai.verdict == APPROVE`，report `human.verdict ∈ {approved, approved-with-comments}`）+ profile 追加步全部通过（含其注册门禁的 sign_off 校验）。流转 S8。
