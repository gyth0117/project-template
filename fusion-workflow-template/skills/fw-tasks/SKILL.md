---
name: fw-tasks
description: 阶段 S5 + 门禁 G5。将 plan.md 拆解为按依赖排序的任务清单 tasks.md。前置：G4 已放行。
---

# fw-tasks — 任务清单（S5 + G5）

## S5 产物生成

1. 输入：`specs/<feature>/plan.md`（校验 G4 放行）
2. 读 `.fusion/templates/tasks-template.md`
3. 拆解规则（spec-kit 骨架 + superpowers 粒度纪律）：
   - **任务按模块分组（Module Groups，v0.2）**：组序 = plan.md 模块 DAG 拓扑序（自底向上开发序）；每组自含该模块的单测、实现、与已并入下层模块的集成/mock 任务——组完成即模块可冻结
   - 组内**按用户故事组织**，故事内任务独立可并行
   - 粒度：单任务一个 session 内可完成并自验（约 2-5 分钟微任务或一个明确函数/模块级单元）
   - 每任务标注：`[ID] [P?] [US?] 描述` + **精确文件路径** + 依赖任务 ID
   - 测试任务**先于**实现任务列出（TDD：先写失败测试）
   - 涉及 DUT 的 AC 按 spec.md `modules` 字段归属：随所属模块组列出「场景化 DUT 验证」任务（S6 分支上执行，fw-implement ④），另单列「硬件验证任务」Phase 指向 S7.dut 整机全集复跑 + Human 真机操作验收
4. 产出 `specs/<feature>/tasks.md`

## G5 对抗审查（G-ADV，预算 3）

fw-router 按 `.fusion/agents/adversarial-tasks-reviewer.md` 派发。攻击面：依赖图完整性（无环、无孤儿）、并行标注安全性（同文件冲突）、任务与 AC 追溯性（每条 AC 至少映射一个任务）、粒度超标、验收可测性、**模块组序与 plan.md DAG 拓扑序一致性、组完整性（模块冻结所需测试齐备）**。

REVISE → 本技能修订 → scoped re-review → 耗尽升级。

## 完成标志

tasks.md 存在且 `sign_off.ai.verdict == APPROVE`。
