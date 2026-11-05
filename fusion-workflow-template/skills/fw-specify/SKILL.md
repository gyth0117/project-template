---
name: fw-specify
description: 阶段 S3 + 门禁 G3。从 design.md 生成 spec.md + 可交互原型，走 AI 对抗 + Human 裁决双签。前置：G2 已放行。触发词：规格、specify。
---

# fw-specify — 规格生成与共签（S3 + G3）

## S3 产物生成

1. 输入：`specs/<feature>/design.md`（必须存在）+ constitution.md
2. 读 `.fusion/templates/spec-template.md`
3. 产出 `specs/<feature>/spec.md`：
   - 用户故事按 P1/P2/P3 排序，**每条独立可测**（单实现一条故事即构成可用 MVP）
   - 验收场景用 Given/When/Then；**每条 AC 必须可测**——specify 阶段就要想清楚它在 S7 的哪一层验证（mock / unit / DUT），标注 `verify-layer: mock|unit|dut`
   - **每条 AC 必须标注关联模块 `modules: [M1, M3, ...]`**（模块 id 与 design.md 拆解一致；`verify-layer: dut` 的 AC 缺 modules = G3 Critical）——S6 场景化 DUT 验证按此字段筛选用例
   - 涉及硬件行为的 AC 必须写明 DUT 上可观察的判定信号（串口输出、状态灯、响应时序等）
   - **「参数冻结表」章节必填**：所有具体数值/阈值/超时/精度/技术栈版本参数一律落在这里（从 constitution 下沉），每行标注类别、依据、关联 AC；孤儿参数（无 AC 关联）= G3 Critical
4. frontmatter 初始化 `sign_off`（G-SIGN 格式，双侧 pending）

## S3 可交互原型生成（v0.3，spec.md 完成后、G3 前）

1. 基于 design.md 的「方案备选」和 spec.md 的「用户故事」，生成 `specs/<feature>/prototype/`：
   - UI 项目：HTML + JS 单页 demo（mock 数据驱动，可浏览器直接打开）
   - 非 UI 项目：CLI 交互脚本（mock 数据驱动，可本地直接运行）
2. 原型只表达**交互流程与信息架构**，不承载真实业务逻辑，不接入真实数据
3. 用 AskUserQuestion 呈递给 Human：

```
原型已生成: specs/<feature>/prototype/<入口文件>
请亲手操作，确认交互流程是否符合预期。
请回复: [continue | revise（指出问题） | reject]
```

- continue → 记 `.fusion-state.yaml` P3 节点 `status: continue`（附 note）→ 进入 G3
- revise → 按意见修订原型（意见原文记 note）→ 重新呈递；**连续 3 次 revise 暂停**，先与 Human 对齐方向
- reject → 回到 design.md 重新审视方案
- Human 在操作中提的技术意见仅供参考，不强制采纳；未采纳须在 plan.md「关键决策记录」注明取舍理由

## G3 共签门禁（G-SIGN，预算 3）

前置：P3 节点 `status == continue`（gates.md H-PREVIEW 校验）。

### ① AI 侧对抗审查

fw-router 按 `.fusion/agents/adversarial-spec-reviewer.md` 派发（全新上下文）。重点攻击：AC 可测性、verify-layer 标注正确性、modules 关联标注完整性、参数冻结表完备性、DUT 判定信号可观察性、用户故事独立性、边界情况覆盖。

AI 侧通过 → verdict 记 `recommend-approve`，附 findings。

### ② Human 裁决

用 AskUserQuestion 呈递：

```
AI 审查结论: recommend-approve / recommend-revise
Critical: <逐条>
Important: <逐条>
请裁决: [approve | reject | approve-with-comments]
```

- approve → 回填 human 签名块 → 双签完成 → 流转 S4
- reject / AI 侧 REVISE → 本技能修订 spec.md → 重走 ①②

## 完成标志

spec.md 存在、P3 `status == continue`、且满足 gates.md 校验：`ai.verdict == recommend-approve` **且** `human.verdict ∈ {approved, approved-with-comments}`。
