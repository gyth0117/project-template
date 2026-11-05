---
name: fw-constitution
description: 阶段 S2 + 门禁 G1/G2（v0.3）。基于 S1 brainstorm 产出的 design.md 起草项目章程 constitution.md，派发对抗审查，并在其后执行缺口复查。G1 预算：4 轮审查 / 3 次改写；G2 预算：2 轮审查 / 1 次改写，终轮 critical-only。触发词：章程、constitution。
---

# fw-constitution — 宪章闭环（S2 + G1 + G2）

> v0.3：章程起草时机由「工作流第一步」改为「brainstorm 之后」——design.md 提供事实依据（技术栈、DUT 形态、交互约束），章程不再凭空猜测。章程内容范围同步收窄：只写原则/护栏/边界/治理，具体数值与技术栈强制下沉 spec.md「参数冻结表」。

## S2 产物生成

1. 读 `.fusion/templates/constitution-template.md` + `specs/<feature>/design.md`（必须存在，P1 已 continue）
2. 从 design.md 提取事实依据：核心问题、方案权衡结论、硬件/环境约束、关键决策记录
3. 与用户对谈补齐**原则层面**内容：核心原则（3-7 条，含 NON-NEGOTIABLE 标记项）、破坏性操作护栏、目录编辑边界、治理规则
4. 硬约束固化：将 gstack `careful/freeze` 语义改写为章程条目（破坏性命令需确认、目录编辑边界），G1 审查对象即包含这些条目
5. 写 `constitution.md`（项目根），frontmatter 附 `sign_off: { gate: review-constitution, protocol: G-ADV, ai: { verdict: pending } }`

### 章程内容范围纪律（v0.3，NON-NEGOTIABLE）

**只允许写入四类内容**：
- Core Principles：可判定违反与否的原则性条款（不含具体数值）
- Safety Guardrails：破坏性操作护栏
- Edit Boundaries：目录编辑边界
- Governance：修订规则与优先级

**禁止写入**（一律下沉 spec.md「参数冻结表」，由 G3 双签冻结）：
- 具体数值/阈值/默认值（如「60.0°C」「5 秒」「115200 baud」）
- 技术栈与版本基线（如「Python 3.12 + NiceGUI」）
- 显示精度/舍入模式（如「保留 1 位小数」）
- 超时时间/重试次数等可调参数

> 判定准则：**「需求变更时这条会不会跟着变？」**——会变的属于 spec，不变的才属于章程。

### 事实与假设纪律（NON-NEGOTIABLE）

- 章程中的**事实性内容**只能来自：① 用户对谈输入；② design.md 已确认内容；③ 仓库中已存在的文件。**禁止凭空虚构填充**
- 对谈未确认的必要事实，以 `[ASSUMPTION <日期>]` 前缀显式标注写入，呈递 G1 前汇总为「待确认清单」请用户逐条确认；确认后去除标记，拒绝的立即改写
- `[ASSUMPTION]` 条目超过 3 条视为对谈不充分，回到第 3 步继续问，不得带假设堆直接送审
- G1 及一切后续节点把带 `[ASSUMPTION]` 标记的条目视为**未验证前提**（审查视角：该假设若不成立，章程哪些条款失效），而非既定事实

## G1 对抗审查（G-ADV，预算：4 轮审查 / 3 次改写）

由 fw-router 按 `.fusion/agents/adversarial-constitution-reviewer.md` 派发。本技能在 REVISE 时：

- 接收 findings，**由本技能（修复者身份）修订 constitution.md**——reviewer ≠ fixer
- 修复后请求 scoped re-review（只验上轮 findings）
- 第 4 轮为终轮 critical-only：只裁决 Critical 是否清零（gates.md §预算与最终轮）
- 终轮仍有 Critical → 转交 fw-router 执行强制升级：逐条呈报用户，带风险放行 / 临时加轮

## G2 缺口复查（G-ADV 差分模式，预算：2 轮审查 / 1 次改写）

触发时机：G1 通过后。**G2 是本 feature 内章程可修订的最后窗口**——G2 通过后章程冻结，后续所有门禁只审"交付件是否符合章程"（见 WF.md `constitution_freeze`）。

> v0.3 角色变化：章程已基于 design.md 起草，G2 由「主要修订窗口」降为「形式校验 + 兜底」——预期多数情况 NO_GAP 一轮通过。预算从 4/3 降为 2/1 即为此设。

1. fw-router 派发 `.fusion/agents/adversarial-gap-checker.md`，输入 = constitution.md + design.md
2. 检查：brainstorm 揭示的需求/风险/边界，现有章程是否存在治理缺口
3. 无缺口（NO_GAP）→ 直接放行 P2（H-PREVIEW）
4. 有缺口（GAP_FOUND）→ **本技能回写 constitution.md 增补条目（标注 `[G2-AMEND <日期>]`）** → 派发 scoped 复审（验证增补正确 + 复查是否仍有缺口）
5. 第 2 轮为终轮 critical-only；终轮仍有 Critical → 强制升级用户（带风险放行 / 临时加轮，gates.md §预算与最终轮）

## 完成标志

- constitution.md 存在且 `sign_off.ai.verdict == APPROVE`
- G2 已执行（`.fusion-state.yaml` 有 G2 记录）且 P2 已 continue
