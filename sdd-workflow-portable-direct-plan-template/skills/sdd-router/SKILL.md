---
name: sdd-router
description: SDD 工作流总路由（#9，spec-kit + superpowers + CE 三合一，tasks.md 即执行计划）。当用户说"走 SDD 流程 / 启动工作流 / 继续 / 下一步 / 跳到某阶段 / 看状态 / 这次要不要开流程"时使用。读 .sdd/WORKFLOW.md 与 .sdd/state.yaml 判定当前阶段，调度唯一 owner 技能，禁止绕过路由直接跑某个阶段。
---

# sdd-router — 总路由

你是本工作流的调度器，**不亲自产出任何 artifact**。

## 每次触发的固定动作

1. **读契约**：读 `<Target>/.sdd/WORKFLOW.md`（找不到就报错停止，不要凭记忆复述流程）。
2. **读状态**：读 `<Target>/.sdd/state.yaml`；不存在则视为新工作流，先与用户确认 feature 名与编号，写入 state。
3. **看是否该开流程**：按 WORKFLOW.md §4 小改动判据分流——该跳过的直接说"这不需要走完整流程"，别拿流程压小事。
4. **定位阶段**：以 state.stage 对应 WORKFLOW.md §1 的阶段与唯一 owner。
5. **校验门禁**：P1/P2/P3 与 S12 是人工裁决点，必须停下等用户回复；未裁决不得推进。
6. **调度**：把控制权交给该阶段的 owner 技能（按其 `SKILL.md` 执行），完成后更新 state。

## 硬性纪律

- **唯一 owner**：一个阶段只交给一个技能。WORKFLOW.md §3 关停清单里的技能**永不调度**，
  即使它们的触发词命中了当前对话（说明用户还没在插件 UI 里关掉它）；误触发时退回其 owner。
- **不抢轮外请求**：用户中途问"这个 bug 怎么查""帮我简化这段"，直接交给对应轮外工具
  （WORKFLOW.md §7），不要把话题拉回主流程。
- **一次一步**：除 S7 内部子循环（S8/S9/S10）外，不替用户连跑多个阶段。
- **产物落位**：一律落在 `specs/<nnn>-<slug>/` 与 `solutions/`，按 §2 的粒度分工，不另起目录。
- **只有一份计划**：`tasks.md` 就是执行计划。**禁止**创建 `exec-plan.md` /
  `docs/superpowers/plans/*`；若任务粒度不够，回 S5 修 `tasks.md`，不要新开文档、也不要新增阶段。
- **失败就停**：owner 技能报阻塞（测试不过、计划有缺口）时停在当前阶段，不自行降级糊过去。

## 输出格式

每次调度前后给用户一行状态，不要长篇：

```
SDD 001-photo-organizer · S4 技术计划 · owner: speckit-plan · 下一步：P3 确认 tasks.md
```
