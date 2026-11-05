---
name: uw-tasks
description: 阶段 S5 + 门禁 G5。将 plan.md 拆解为按依赖排序的任务清单 tasks.md。前置：G4 已放行、P4.continue。
---

# uw-tasks — 任务清单（S5 + G5）

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S5` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；领域验证任务的分组要求通常由此提供）。

## S5 产物生成

1. 输入：`specs/<feature>/plan.md`（校验 G4 放行 + P4.continue）
2. 读 `.fusion/templates/tasks-template.md`
3. 拆解规则（spec-kit 骨架 + superpowers 粒度纪律）：
   - **任务按模块分组（Module Groups）**：组序 = plan.md 模块 DAG 拓扑序（自底向上开发序）；每组自含该模块的单测、实现、与已并入下层模块的集成/mock 任务——组完成即模块可冻结
   - 组内**按用户故事组织**，故事内任务独立可并行
   - 粒度：单任务一个 session 内可完成并自验（约 2-5 分钟微任务或一个明确函数/模块级单元）
   - 每任务标注：`[ID] [P?] [US?] 描述` + **精确文件路径** + 依赖任务 ID
   - 测试任务**先于**实现任务列出（TDD：先写失败测试）
   - **（2.0）ui-facing 模块组**末尾须含「Human demo 验收」任务条目（对应 gates.md G6.m 步骤④ / uw-implement 循环⑤的 demo 启动与验收记录）
   - **（2.0）领域验证任务**（按 spec.md `verify-layer` 与 `modules` 字段归属）：profile 追加验证层的 AC，其验证任务随所属模块组列出（S6 分支上执行）；整机/全集级验证 Phase 单列，指向 S7 追加步骤
4. 产出 `specs/<feature>/tasks.md`

## G5 对抗审查（G-ADV，预算 3）

uw-router 按 `.fusion/agents/adversarial-tasks-reviewer.md` 派发（若 profile 声明 `gate_extensions.G5`，router 同时内联该增量）。攻击面：依赖图完整性（无环、无孤儿）、并行标注安全性（同文件冲突）、任务与 AC 追溯性（每条 AC 至少映射一个任务）、粒度超标、验收可测性、**模块组序与 plan.md DAG 拓扑序一致性、组完整性（模块冻结所需测试齐备，含 ui-facing 组的 demo 验收条目）**。

REVISE → 本技能修订 → scoped re-review → 耗尽升级。

## 完成标志

tasks.md 存在且 `sign_off.ai.verdict == APPROVE`。G5 通过后 → P5 预览（focus = 任务分组 / 并行标注 / 总规模），P5.continue 后进入 S6。
