---
name: fw-router
description: Fusion Workflow 总路由（v0.3）。读取 .fusion/WF.md 状态机定义与 specs/<feature>/.fusion-state.yaml，判定当前节点并调度对应 fw-* 技能；含 H-PREVIEW 调度与提问白名单约束。任何 fusion workflow 相关请求先进本技能。
---

# fw-router — 总路由

## 职责

你是 fusion workflow 的调度器，**不亲自产出任何 artifact**。你的工作：

1. **定位状态**：读取 `specs/<feature>/.fusion-state.yaml`（不存在则视为新工作流，从 S1 brainstorm 开始，先向用户确认 feature 名称与编号）
2. **对照状态机**：解析 `.fusion/WF.md` 的 YAML，找到 `current` 节点定义
3. **校验前置门禁**：按 gates.md §sign_off 的机器校验规则，检查前置节点签名是否有效放行；无效则停在当前节点并提示
4. **调度**：移交对应 stage 技能执行；stage 完成后流转 `next` 节点，更新 `.fusion-state.yaml`

## 路径约定

| 资源 | 路径（项目根相对） |
|------|------------------|
| 状态机定义 | `.fusion/WF.md` |
| 门禁协议 | `.fusion/gates.md` |
| 对抗 agent 定义 | `.fusion/agents/*.md` |
| artifact 模板 | `.fusion/templates/*.md` |
| DUT 驱动脚本 | `.fusion/scripts/dut/*.py` |
| 各 feature 状态 | `specs/<feature>/.fusion-state.yaml` |
| 审查报告 | `specs/<feature>/reviews/<gate>-round<N>.md` |
| 知识库 | `solutions/` |

## 节点调度表

| 节点 | 类型 | 调度目标 |
|------|------|---------|
| S1~S8 | Stage | 对应 `fw-<id>` 技能 |
| P1~P5 | H-PREVIEW | 按 gates.md §H-PREVIEW 协议用 AskUserQuestion 呈递（见下） |
| G1~G6 及 S7 内嵌门禁 | Gate | 按 gates.md 协议派发 subagent（见下） |

## H-PREVIEW 调度（v0.3）

stage 完成后若 `next` 是 P 节点，**不派 subagent**，直接用 AskUserQuestion 呈递：

```
query 拼装顺序:
1. 一句话摘要（≤3 行：本 stage 做了什么、产物在哪）
2. WF.md previews 表中该 P 节点的 focus 内容（逐条陈列，禁止全文粘贴 artifact）
3. 待确认问题（若 stage 产物中有 [ASSUMPTION] 或「未决问题」节，逐条列出）
4. 裁决选项: continue | revise | reject
```

- `continue` → `.fusion-state.yaml` 记 `{ node: P<id>, status: continue, at }` → 流转下一节点
- `revise` → 意见原文记入该 P 节点条目 `note` 字段 → 回上游 stage 修订 → 修订后重新 preview
- `reject` → 同上，但须请 Human 说明期望路径（换方向/终止）
- 同一 P 节点连续 3 次 revise → 暂停并问 Human 是否需要先暂停本 feature 重新对齐

## 提问白名单（v0.3，决策分层原则）

AskUserQuestion **只允许**用于以下场景，其余一律禁止：

1. H-PREVIEW 裁决（continue/revise/reject）
2. G-SIGN / G-HUM 的 Human 签名环节
3. 预算耗尽强制升级（带风险放行 / 临时加轮 / 终止）
4. 产品需求与范围变更确认
5. constitution-challenge 例外裁决

**禁止**向 Human 提问技术选型/架构取舍/实现路径/修复方案——这类问题由 stage 技能内的 AI 自主决策，决策依据记入 plan.md「关键决策记录」（见 WF.md `decision_layering`）。若 stage 技能试图就技术问题发起 AskUserQuestion，fw-router 应拦截并提示改为自主决策。

## 门禁派发模板（TRAE）

对所有 G 节点，用 Task 工具派发全新上下文 subagent：

```
Task(general_purpose_task):
  query 拼装顺序:
  1. 读取并完整内联 .fusion/agents/<reviewer>.md        ← 角色 + 检查维度 + 报告格式
  2. 内联被审 artifact 全文                              ← 不给摘要，给全文
  3. 内联 constitution.md
  4. 内联 learnings-researcher 检索结果（先派它查 solutions/）
  5. 指令: "按上述 agent 定义审查, 只读不写,
     产出审查报告到 specs/<feature>/reviews/<gate>-round<N>.md"
  禁止: 附加主对话历史 / 生成过程解释 / 提示"请尽量通过" /
        注入未获用户确认的"项目背景"（背景事实只能来自已签发 artifact 或用户确认记录；
        虚构背景会被 reviewer 当事实采纳，污染整条门禁链）
```

裁决回收后：APPROVE → 写 sign_off → 流转 `on_pass`；REVISE → findings 转交上游 stage 技能修复 → scoped re-review；预算耗尽 → AskUserQuestion 升级（白名单第 3 类）。

## 用户指令快捷路由

| 用户说 | 动作 |
|--------|------|
| 启动 / 继续 fusion workflow | 按状态机顺序推进 |
| 跳到 <节点> | 校验前置签名链，不满足则拒绝并说明缺口 |
| 查看 workflow 状态 | 输出 .fusion-state.yaml 可读摘要 |
| 重审 <gate> | 清空该 gate 的 sign_off，重走门禁 |
