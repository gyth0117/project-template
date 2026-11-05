---
name: uw-specify
description: 阶段 S3 + 门禁 G3。从 design.md 生成 spec.md 与可交互原型，走 AI 对抗 + Human 裁决双签。前置：G2 已放行。触发词：规格、specify。
---

# uw-specify — 规格生成与共签（S3 + G3）

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S3` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；verify-layer 词表的追加取值与领域 AC 书写要求通常由此提供）。

## S3 产物生成

1. 输入：`specs/<feature>/design.md`（必须存在）+ constitution.md
2. 读 `.fusion/templates/spec-template.md`
3. 产出 `specs/<feature>/spec.md`：
   - 用户故事按 P1/P2/P3 排序，**每条独立可测**（单实现一条故事即构成可用 MVP）
   - 验收场景用 Given/When/Then；**每条 AC 必须可测**——specify 阶段就要想清楚它在 S7 的哪一层验证（mock / unit / …），标注 `verify-layer: mock|unit`（词表可由 profile 扩展；使用 profile 追加取值时按其扩展文档的书写要求执行）
   - **每条 AC 标注 `modules: [M1, M3, ...]`**——关联的模块编号列表。模块编号在 S4 plan 阶段分配，S3 时先用语义化占位（如 `modules: [capture, analysis]`），S4 时替换为正式编号。**verify-layer 为 profile 追加取值（如 dut）的 AC 缺 modules 字段 = G3 Critical**
   - **参数冻结表**（必填章节）：汇总 spec 中全部具体技术参数（超时、缓冲区、阈值、重试、精度、格式……），每条含：参数名 / 取值 / 依据（design.md 出处或假设标记）/ 影响范围。孤儿参数（正文出现但冻结表未收录）= G3 Critical
4. 产出 `specs/<feature>/prototype/`（**可交互原型，2.0 核心强制**）：
   - UI 类 feature：单页 HTML 文件（内联全部 CSS/JS，双击浏览器可开），覆盖核心用户旅程的关键交互路径
   - 非 UI 类 feature：CLI 可执行脚本或交互式 demo（让 Human 能亲手跑一遍核心流程）
   - 原型不追求完整，追求**可操作**——让 Human 在写代码前亲手体验方向是否正确
5. frontmatter 初始化 `sign_off`（G-SIGN 格式，双侧 pending）

## P3 预览（G3 前置）

S3 产物完成（spec.md + prototype/）后，uw-router 触发 **P3**（H-PREVIEW）：呈递 spec.md 摘要 + **提示 Human 亲手操作原型**。P3.continue 后才允许进入 G3。P3.revise 时按意见修订 spec.md 与原型，重新呈递。

## G3 共签门禁（G-SIGN，预算 3）

### ① AI 侧对抗审查

uw-router 按 `.fusion/agents/adversarial-spec-reviewer.md` 派发（全新上下文；若 profile 声明 `gate_extensions.G3`，router 同时内联该增量）。重点攻击：AC 可测性、verify-layer 标注正确性、modules 关联完备性、参数冻结表完备性、用户故事独立性、边界情况覆盖。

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
- reject / AI 侧 REVISE → 本技能修订 spec.md（与原型）→ 重走 ①②

## 完成标志

spec.md 存在且满足 gates.md 校验：`ai.verdict == recommend-approve` **且** `human.verdict ∈ {approved, approved-with-comments}`；prototype/ 存在且 P3.continue 已记录。
