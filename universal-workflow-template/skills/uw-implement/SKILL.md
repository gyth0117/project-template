---
name: uw-implement
description: 阶段 S6 + 门禁 G6.m/G6.final。逐模块小循环：自底向上按模块 DAG 拓扑序，每模块开分支 → 模块内子代理 TDD → G6.m scoped 对抗审查 →（profile 声明的额外放行步骤，若有）→（ui-facing 模块 Human demo 验收）→ merge 主线单次提交 → 模块冻结。全模块合并后过 G6.final 轻量全量终审。前置：G5 已放行、P5.continue。
---

# uw-implement — 逐模块实现（S6 module-loop + G6.m/G6.final）

> V 模型增量开发——自顶向下拆解定接口（S4 已冻结），自底向上逐模块实现、审查、测试、冻结。不再全量批处理。

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S6` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；G6.m 与 merge 之间的模块级额外放行步骤通常由此声明）。

## S6 模块循环（自底向上）

```
读 plan.md 的模块分层 DAG → 拓扑序 = 开发序（L1 基础/适配 → L2 协议/解析 → L3 域逻辑 → L4 编排 → L5 入口）

for module in 拓扑序:
    ① 开分支 feat/<module-id>（自最新主线）
    ② 模块内任务循环（tasks.md 该模块组，按依赖序）:
       a. 派发 implementer subagent（全新上下文）
          输入: 任务条目全文 + 涉及文件路径 + constitution.md + 该模块接口契约
          职责: TDD 实现该任务（先写失败测试→实现→通过）、自验、报告
          输出: { status: DONE|BLOCKED, files_changed: [], test_evidence: "" }
       b. 派发 task-reviewer subagent（全新上下文）
          输入: 任务条目 + 模块分支 diff + a 的报告
          攻击: 规格合规（对照任务要求+接口契约）+ 代码质量（边缘/错误处理/DRY）
          裁决: ✅ 通过 | ❌ findings
       c. 若 ❌ → findings 回传新 implementer 修复 → scoped re-review
          每任务修复轮上限 5；耗尽 → 该任务标记 ESCALATE（模块不得 merge，升级 Human）
       模块完成判据: 该模块组任务全勾 + 模块测试全绿（单测 + 与已并入下层模块的集成/mock）
    ③ G6.m 对抗审查（G-ADV scoped，budget 3）——协议见 gates.md §G6
       输入: 模块分支 diff vs 主线 + 接口契约 + 模块任务组 + constitution + learnings
       报告: reviews/review-code-<module-id>-round<N>.md
       REVISE → 分支内修复 → scoped re-review；预算尽 → 升级用户
    ④（profile 声明的额外放行步骤，若有）：manifest 经 extra_freeze_condition 声明的
       模块级额外冻结条件须满足（对应标注模块按 profile 词表识别）——未满足不得 merge
    ⑤（ui-facing 模块，2.0）：plan.md 标注 ui-facing 的模块，merge 前须 Human demo 验收
       （WF.md G6.m.ui_gate）——AI 启动可运行 demo，Human 亲手操作确认交互符合预期，
       验收意见记入 .fusion-state.yaml 对应 S6.<module-id> 条目；
       验收发现问题 → 分支内修复后重新 demo（不消耗 G6.m 预算）
    ⑥ 全绿 +（如适用）④⑤ 通过 → merge 主线（--no-ff，单次 Conventional Commit: feat(<module-id>): ...）
       → 模块冻结（接口锁定）→ 记 .fusion-state.yaml: { node: S6.<module-id>, status: frozen, merge_commit, at }
```

**隔离原则**：implementer 不自行派生子代理、不审查自己；reviewer 无编辑权。所有子代理派发用 TRAE Task 工具保证全新上下文。

## 并行执行

- 同层无依赖模块可并行开分支开发（tasks.md 标注 `[P]` 且不同文件）；**merge 按拓扑序串行**，后并者负责解决冲突并重跑自身模块测试
- 模块内 `[P]` 任务并行规则同前（不同文件、无顺序依赖）

## 模块冻结纪律（禁止顺手改）

- 冻结模块公共接口锁定，后续模块不得静默更改
- 确需变更/修缺陷 → 重开该模块 mini-cycle（①~⑥ 全走）+ 受波及下游模块全量回归，缺一不可
- 范围外发现（其他模块的问题）→ G6.m 报告记 observations 移交，不阻塞当前模块

## G6.final 全量轻量终审（G-ADV，budget 2）

全模块合并后执行**唯一一次全量审查**，scope 限制：只查模块间集成缝隙 / 接口契约一致性 / 跨模块错误处理与资源流转，**不重审**已冻结模块内部。

- 输入：主线全量 diff（S6 起点基线）+ plan.md 接口契约集 + constitution.md
- 报告：`reviews/review-code-final-round<N>.md`
- REVISE → fix 分支修复 → scoped re-review；耗尽 → 升级 Human

## 完成标志

plan.md DAG 全模块 frozen（state yaml 有对应条目）+ G6.final `sign_off.ai.verdict == APPROVE`（汇总报告含各模块 G6.m 索引）。
