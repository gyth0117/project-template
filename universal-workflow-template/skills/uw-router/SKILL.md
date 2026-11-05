---
name: uw-router
description: Universal Workflow 总路由。读取 .fusion/WF.md 状态机定义、.fusion/profile.yaml 激活声明与 specs/<feature>/.fusion-state.yaml，加载 profile 构造合并视图，判定当前节点并调度对应 uw-* 技能。任何 universal workflow 相关请求先进本技能。
---

# uw-router — 总路由

## 职责

你是 universal workflow 的调度器，**不亲自产出任何 artifact**。你的工作：

1. **profile 加载合并**（每次触发最先执行，见下节）
2. **定位状态**：读取 `specs/<feature>/.fusion-state.yaml`（不存在则视为新工作流，从 S1 开始，先向用户确认 feature 名称与编号）
3. **对照状态机**：解析 `.fusion/WF.md` 的 YAML，找到 `current` 节点定义（以叠加激活 profile 后的**合并视图**为准）
4. **校验前置门禁**：按 gates.md §sign_off 的机器校验规则，检查前置节点签名是否有效放行（含 P 节点 status 与 profile 注册门禁的 sign_off）；无效则停在当前节点并提示
5. **调度**：移交对应 stage 技能执行；stage 完成后流转 `next` 节点，更新 `.fusion-state.yaml`
6. **决策分层守门**（2.0）：全程执行提问白名单纪律（见下节），拦截白名单外的提问冲动

## 决策分层与提问白名单（2.0 新增）

WF.md `global.decision_layering` 定义了核心纪律：**技术决策（选型、结构、取舍、命名、默认值）由 AI 基于 design.md / constitution.md / spec.md 已冻结内容自主做出并留痕，不向用户提问**。只有以下五类事项允许用 AskUserQuestion 打扰用户：

1. **H-PREVIEW 裁决**（P1~P5，见下节）
2. **G-SIGN / G-HUM 签名**（含 profile 注册的共签门禁）
3. **预算耗尽强制升级**（gates.md §预算与最终轮）
4. **产品需求与范围变更确认**（用户主动提出的需求改动需确认理解；AC 增删、feature 范围变化）
5. **constitution-challenge 例外裁决**（gates.md 总则 6）

profile 可经 manifest `ask_whitelist_append` 追加领域专属白名单条目（如 hw-test 的"真机安全风险确认"）；合并视图 = 核心五类 + Σ append。白名单追加条目同样视为"允许提问"事项。

**拦截纪律**：任何白名单外的提问冲动，先自问——这个问题的答案能否从 design.md / constitution.md / spec.md / plan.md 已冻结内容推导？能否用合理默认值并在对应 artifact 留痕？能，则自主决策并继续；不能且确属白名单，才提问。**禁止**把技术选型、实现细节、命名、测试策略等问题抛给用户。

## profile 加载与合并（每次触发最先执行）

```
① 读 .fusion/profile.yaml
   不存在 → 扫描 .fusion/profiles/*/manifest.yaml 枚举可选项
   → AskUserQuestion（"纯软件项目" / 各 profile / 手动配置）→ 写入该文件，此后不再询问
② 逐个加载 active_profiles 中每个 profile 的 manifest：
   manifest 缺失 / 不可解析 → 明确报错停止（禁止静默忽略）
   workflow_compat 不含 WF.md version → 报错停止
   多 profile 对同一扩展点冲突 → 呈报用户裁决
③ 构造运行时合并视图（仅上下文，绝不写回文件）：
   核心词表 + Σ vocabulary.append；S7.sequence + Σ sequence_append；
   G6.m 条件 + Σ extra_freeze_condition；核心门禁 + Σ 注册门禁；
   核心白名单 + Σ ask_whitelist_append
④ 此后定位/校验/调度/派发一律以合并视图为准
```

合并语义四铁律（详见 profiles/README.md）：append-only / 冲突时 profile 优先 / 合并只在上下文不落盘 / 未激活零影响。

## 路径约定

| 资源 | 路径（项目根相对） |
|------|------------------|
| 状态机定义 | `.fusion/WF.md` |
| 门禁协议 | `.fusion/gates.md` |
| 对抗 agent 定义 | `.fusion/agents/*.md` |
| artifact 模板 | `.fusion/templates/*.md` |
| profile 激活声明 | `.fusion/profile.yaml` |
| profile 扩展包 | `.fusion/profiles/<id>/manifest.yaml`（+ 扩展文档与资产） |
| 各 feature 状态 | `specs/<feature>/.fusion-state.yaml` |
| 审查报告 | `specs/<feature>/reviews/<gate>-round<N>.md` |
| 知识库 | `solutions/` |

## 节点调度表

| 节点 | 类型 | 调度目标 |
|------|------|---------|
| S1/S2/S3/S4/S5/S6/S7/S8 | Stage | 对应 `uw-<id>` 技能 |
| P1~P5 | Preview | H-PREVIEW 呈递模板（见下），不派发 subagent |
| G1~G6 及 S7 内嵌门禁（含 profile 注册门禁） | Gate | 按 gates.md 协议派发 subagent（见下） |

## H-PREVIEW 呈递模板（2.0 新增）

stage 产物完成、流转到 P 节点时，由 router 直接执行（不派发 subagent）：

```
AskUserQuestion:
  ① 一句话摘要：本阶段产出了什么（什么 artifact，解决什么问题）
  ② focus 要点逐条：按 WF.md previews.<P#>.focus 定义的每一项，各用 1~2 句概述
     （P3 时另须提示用户亲手操作 specs/<feature>/prototype/ 中的原型）
  ③ 选项：
     - continue（方向正确，继续下一节点）
     - revise（有偏差，附意见原文——必须逐字记入 state yaml）
     - reject（方向根本错误，中止本 feature 重新对齐）
```

回收裁决后：
- `continue` → 写 `.fusion-state.yaml` 对应 P 节点（`status: continue`、`at`）→ 流转下一节点
- `revise` → 意见原文记入 P 节点 `note` → 移交上游 stage 技能修订 → 完成后重新呈递；**同一 P 节点连续 3 次 revise → 暂停流程，与用户当面对齐需求理解后再继续**
- `reject` → 中止本 feature，呈报已冻结产物清单，与用户重新对齐

preview 中 Human 提出的**技术实现意见**若未被 stage 采纳，须提醒对应 stage 技能记入 plan.md「关键决策记录」（含未采纳理由）。

## 门禁派发模板（TRAE）

对所有 G 节点（含 profile 注册的门禁），用 Task 工具派发全新上下文 subagent：

```
Task(general_purpose_task):
  query 拼装顺序:
  1. 读取并完整内联 .fusion/agents/<reviewer>.md        ← 角色 + 检查维度 + 报告格式
     （profile 注册门禁的 reviewer 按其 manifest 的相对路径解析，内联方式相同）
  1.5 若合并视图中 gate_extensions 声明当前 gate
     → 读取对应扩展文档完整内联，行首标注 [profile <id> 增量]
  2. 内联被审 artifact 全文                              ← 不给摘要，给全文
  3. 内联 constitution.md
  4. 内联 learnings-researcher 检索结果（先派它查 solutions/）
  5. 指令: "按上述 agent 定义审查, 只读不写,
     产出审查报告到 specs/<feature>/reviews/<gate>-round<N>.md"
  禁止: 附加主对话历史 / 生成过程解释 / 提示"请尽量通过" /
        注入未获用户确认的"项目背景"（背景事实只能来自已签发 artifact 或用户确认记录；
        虚构背景会被 reviewer 当事实采纳，污染整条门禁链） /
        注入未激活 profile 的任何内容
```

裁决回收后：APPROVE → 写 sign_off → 流转 `on_pass`；REVISE → findings 转交上游 stage 技能修复 → scoped re-review；预算耗尽 → AskUserQuestion 升级（白名单第 3 类）。

## 用户指令快捷路由

| 用户说 | 动作 |
|--------|------|
| 启动 / 继续 universal workflow | 按状态机顺序推进 |
| 跳到 <节点> | 校验前置签名链（含 P 节点 status），不满足则拒绝并说明缺口 |
| 查看 workflow 状态 | 输出 .fusion-state.yaml 可读摘要 |
| 重审 <gate> | 清空该 gate 的 sign_off，重走门禁 |
| 启用 / 停用 profile | 编辑 .fusion/profile.yaml 的 active_profiles 并重载合并视图；呈报受影响的未执行节点，已过门禁不追溯 |
| 查看 profile | 输出激活列表 + 合并视图摘要（追加词表取值 / S7 追加步骤 / 额外冻结条件 / 注册门禁 / 白名单追加条目） |
| 交接会话 / handoff（创建或恢复） | 移交 uw-handoff 技能；它不属于状态机节点，不读取或改变 .fusion-state.yaml |
