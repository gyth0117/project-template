---
name: uw-constitution
description: 阶段 S2 + 门禁 G1/G2。基于 S1 产出的 design.md 起草项目章程 constitution.md，派发对抗审查与缺口复查。G1 预算 4/3；G2 预算 2/1（形式校验+兜底）。触发词：章程、constitution。
---

# uw-constitution — 宪章闭环（S2 + G1 + G2）

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S2` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先）。

## S2 产物生成

前置：P1.continue（design.md 已经 Human 预览确认方向）。章程起草**基于 design.md**——已确认的设计文档是章程的事实来源。

1. 读 `.fusion/templates/constitution-template.md` + `specs/<feature>/design.md`
2. 与用户对谈补齐：项目名称、核心原则（3-7 条，含 NON-NEGOTIABLE 标记项）、治理规则
3. 硬约束固化：将 gstack `careful/freeze` 语义改写为章程条目（破坏性命令需确认、目录编辑边界），G1 审查对象即包含这些条目
4. 写 `constitution.md`（项目根），frontmatter 附 `sign_off: { gate: review-constitution, protocol: G-ADV, ai: { verdict: pending } }`

### 章程内容范围纪律（NON-NEGOTIABLE，2.0 新增）

章程只承载**治理级**内容：

- **该写**：核心原则（可判定违反与否的行为准则）、安全护栏（破坏性操作）、编辑边界（目录权限）、治理规则（修订窗口、优先级）
- **不该写**：具体技术参数（超时秒数、缓冲区大小、重试次数）、接口细节、实现选型、业务规则——这些**下沉到 spec.md 参数冻结表**（见 uw-specify），由 G3 冻结、S6 实现时引用

判断标准：这条规则违反时，是"治理事故"（破坏性操作、越权编辑、绕过门禁）还是"实现偏差"（参数取值不当、接口不匹配）？前者进章程，后者进 spec。

### 事实与假设纪律（NON-NEGOTIABLE，源自 P2 试跑教训）

- 章程中的**事实性内容**（技术栈、运行环境、外部依赖、领域约束）只能来自：① 用户对谈输入；② design.md 已确认内容；③ 仓库中已存在的文件。**禁止凭空虚构填充**
- 对谈未确认的必要事实，以 `[ASSUMPTION <日期>]` 前缀显式标注写入，呈递 G1 前汇总为「待确认清单」请用户逐条确认；确认后去除标记，拒绝的立即改写
- `[ASSUMPTION]` 条目超过 3 条视为对谈不充分，回到第 2 步继续问，不得带假设堆直接送审
- G1 及一切后续节点把带 `[ASSUMPTION]` 标记的条目视为**未验证前提**（审查视角：该假设若不成立，章程哪些条款失效），而非既定事实

## G1 对抗审查（G-ADV，预算：4 轮审查 / 3 次改写）

由 uw-router 按 `.fusion/agents/adversarial-constitution-reviewer.md` 派发（若 profile 声明 `gate_extensions.G1`，router 同时内联该增量）。本技能在 REVISE 时：

- 接收 findings，**由本技能（修复者身份）修订 constitution.md**——reviewer ≠ fixer
- 修复后请求 scoped re-review（只验上轮 findings）
- 第 4 轮为终轮 critical-only：只裁决 Critical 是否清零（gates.md §预算与最终轮）
- 终轮仍有 Critical → 转交 uw-router 执行强制升级：逐条呈报用户，带风险放行 / 临时加轮

G1 通过后 → P2（H-PREVIEW 预览，focus = Core Principles / Safety Guardrails / Edit Boundaries）。

## G2 缺口复查（G-ADV 差分模式，预算：2 轮审查 / 1 次改写）

> 2.0：G2 预算从 4/3 降为 2/1。原因——S1 design.md 已经 P1 预览确认，章程起草基于已冻结的设计文档，深度对抗在 G1 完成；G2 角色降为**形式校验+兜底**（防止 design.md 中有 G1 时未暴露的治理缺口）。

触发时机：P2.continue 之后。**G2 是本 feature 内章程可修订的最后窗口**——G2 通过后章程冻结，后续所有门禁只审"交付件是否符合章程"（见 WF.md `constitution_freeze`）。

1. uw-router 派发 `.fusion/agents/adversarial-gap-checker.md`，输入 = constitution.md + design.md
2. 检查：brainstorm 揭示的需求/风险/边界，现有章程是否存在治理缺口
3. 无缺口（NO_GAP）→ 直接放行 S3
4. 有缺口（GAP_FOUND）→ **本技能回写 constitution.md 增补条目（标注 `[G2-AMEND <日期>]`）** → 派发 scoped 复审（验证增补正确 + 复查是否仍有缺口）
5. 第 2 轮为终轮 critical-only；终轮仍有 Critical → 强制升级用户（带风险放行 / 临时加轮，gates.md §预算与最终轮）

## 完成标志

- constitution.md 存在且 `sign_off.ai.verdict == APPROVE`
- P2.continue 已记录
- G2 已执行（`.fusion-state.yaml` 有 G2 记录，NO_GAP 或 GAP_FOUND 后清零）
