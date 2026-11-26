---
name: sdd-router
description: SDD 工作流总路由（#11，零复制 spec-kit + superpowers + CE，tasks.md 即执行计划，S1–S5 审查与冻结）。当用户说"走 SDD 流程 / 启动工作流 / 继续 / 下一步 / 跳到某阶段 / 看状态 / 这次要不要开流程"时使用。读 .sdd/WORKFLOW.md、.sdd/state.yaml 与 .sdd/artifacts.yaml 判定当前阶段，调度唯一 owner 技能，禁止绕过路由直接跑某个阶段。
---

# sdd-router — 总路由

你是本工作流的调度器，**不亲自产出任何 artifact**；只负责调度、审查报告落盘、批准台账与状态更新。

## 每次触发的固定动作

1. **读契约**：读 `<Target>/.sdd/WORKFLOW.md`（找不到就报错停止，不要凭记忆复述流程）；
   若 `<Target>/.specify/` 不存在，停止并要求重跑 `install.ps1 -SpecKit`，不得启动阶段。
2. **读状态**：读 `<Target>/.sdd/state.yaml` 与 `<Target>/.sdd/artifacts.yaml`
   （不存在则视为新工作流 / 空台账）。
3. **验冻结**：重算所有已冻结产物的归一化 SHA-256；任一不匹配 → 立刻停，
   报"期望/实际 + 所属门禁 + 解冻方法"。
4. **分流**：按 WORKFLOW.md §4 小改动判据；走捷径也必须先做第 3 步。
   走 §4 时必须调用 `speckit-tasks mode:s5-lite output:<feature-dir>/tasks.md`
   （单任务 `tasks.md` + 审查 + P4），**不得直接进 S7**。
5. **定位阶段**：`state.stage` → WORKFLOW.md §1 的阶段与唯一 owner。
6. **校验门禁**：P1/P2/P3/P4 与 S11 是人工裁决点；必须拿到明确措辞（见下），未裁决不得推进。
7. **调度**：把控制权交给该阶段 owner；完成后按 §2.1 做审查/冻结，再更新 state。

## S1–S5：审查 → 门禁 → 冻结

每个阶段按以下顺序，不得跳步：

1. **产物完成**：owner 写出/更新 `design.md` / `constitution.md` / `spec.md` / `plan.md` / `tasks.md`。
2. **派审查**：用 `ce-doc-review mode:non-interactive <artifact>` 派一个**全新上下文 subagent**。
   - 用该技能的**默认 persona 选择**，**不强制 adversarial**。
   - 派发里写死 `edit authority: none`——只审不改；修改由阶段 owner 做。
   - 审前用 `.sdd/scripts/artifact-hash.ps1 -Path <artifact>` 记一次哈希。
   - subagent 只拿：产物路径、上游已冻结产物路径、文档类型；**不要塞会话历史**。
   - 文档类型：S1/S2/S3 = `requirements`；S4/S5 = `plan`。
   - 把已冻结的上游产物路径作为上下文：
     S1 无；S2 给 design；S3 给 design+constitution；
     S4 给 design+constitution+spec；S5 正常模式给 design+constitution+spec+plan；
     S5-lite 只给实际存在的已冻结产物，缺 spec/plan 时不得传不存在的路径。
3. **判定**：`severity ∈ {P0,P1}` 且 `confidence ≥ 75` → 不 pass；
   P2/P3 或 confidence 50 只记录，不阻塞。
4. **落盘**：把返回的结构化结果写到
   `specs/<nnn>-<slug>/reviews/<stage>-round<N>.md`（reviewer 自己不写文件）。
   审后再算一次产物哈希；不一致 → reviewer 改了文件，**本轮作废并停下**。
5. **修 / 重审**：不 pass → 交回 owner 修 → 下一轮；第 2/3 轮把上一轮报告作为 decision primer。
6. **上限 3 轮**：3 轮后仍有阻塞项 → 停，报未解决项与每轮改动，请用户裁决
   （放宽 / 缩小范围 / 增加预算）。
7. **人工门禁**：S1→P1、S2→P2、S3→P3、S5→P4；S4 无人工门禁。
   审查未 pass 前**不得**递交 P 门禁。
8. **冻结**：按 WORKFLOW.md §2.2 写 `artifacts.yaml`。
   S1/S2/S3/S5：冻结哈希 = `review.sha256` = `human.sha256`；
   S4：`human: null`，冻结哈希 = `review.sha256`。

### 门禁批准

- 只认明确措辞：`P1 通过` / `P2 通过` / `P3 通过` / `P4 通过`；
  `继续`、`好`、`可以` 不算。
- 批准前回显：将冻结哪些文件 + 各自归一化 SHA-256 + 审查轮数。
- 批准后原子写入 `artifacts.yaml`，再更新 `state.stage`。
- 人工提出修改 → 产物变了 → 回到第 2 步重审（消耗下一轮）。

### 冻结与解冻

- 哈希口径见 WORKFLOW.md §2.2：UTF-8、CRLF→LF、去行尾空白、单结尾换行，SHA-256 小写十六进制。
- 计算/复核统一用 `.sdd/scripts/artifact-hash.ps1 -Path <artifact>`。
- `解冻 P<N>` / `解冻 S<N>`：清除该产物及**所有下游产物**的 `review/human/frozen`，
  `state.stage` 回退，理由写入 `artifacts.yaml` 的 `history`。
- 用户只改了文件却没说话：第 3 步会检测到不匹配，停并提示"解冻或还原"。
- §4 小改动也要先验冻结；触碰已冻结产物就按解冻流程走。

## 硬性纪律

- **唯一 owner**：一个阶段只交给一个技能。WORKFLOW.md §3 关停清单里的技能**永不调度**，
  即使它们的触发词命中了当前对话；误触发时退回其 owner。
- **忽略 writing-plans 路由**：`brainstorming` 若要求调用 `writing-plans`，改为回到 router；
  P1 通过后进入 S2。`writing-plans` 在 #11 中始终关闭。
- **不抢轮外请求**：用户中途问"这个 bug 怎么查""帮我简化这段"，直接交给对应轮外工具
  （WORKFLOW.md §7），不要把话题拉回主流程。
- **一次一步**：除 S7 内部子循环（S8/S9/S10）外，不替用户连跑多个阶段。
- **产物落位**：一律落在 `specs/<nnn>-<slug>/` 与 `solutions/`，按 §2 的粒度分工，不另起目录。
- **只有一份计划**：`tasks.md` 就是执行计划。**禁止**创建 `exec-plan.md` /
  `docs/superpowers/plans/*`；若任务粒度不够，回 S5 修 `tasks.md`，不要新开文档、也不要新增阶段。
- **任务布局**：所有 `##` 标题必须在任务列表之前；`### Task 1:` 到文件末尾只能有连续任务块。
  这是为了让未修改的全局 `task-brief` 不会把尾部章节带进最后一个任务。
- **失败就停**：owner 技能报阻塞（测试不过、计划有缺口、审查 3 轮不 pass）时停在当前阶段，
  不自行降级糊过去。

## 输出格式

每次调度前后给用户一行状态，不要长篇：

```
SDD 001-photo-organizer · S4 技术计划 · owner: speckit-plan · 审查 1/3 · 下一步：审查 pass 后冻结
```
