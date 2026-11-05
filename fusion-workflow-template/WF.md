# WF.md — Fusion Workflow 状态机定义

> `fw-router` 的唯一路由依据。修改本文件即修改工作流行为。
> 门禁协议（G-ADV / G-SIGN / G-HUM / H-PREVIEW 的机制细节）见 [gates.md](gates.md)。

```yaml
version: 0.3.0
name: fusion-workflow
# v0.3.0 变更（2026-10-13 用户裁决，基于 MIC_App 实测回溯）：
#   ① S1/S2 顺序调换：brainstorm 先产出 design.md，constitution 基于事实起草，
#      G2 由「修订窗口」降为「形式校验 + 兜底」（budget 降为 2 轮）
#   ② 章程极简化：constitution 只写原则/护栏/边界/治理，具体数值与技术栈
#      强制下沉 spec.md「参数冻结表」（G3 双签冻结）
#   ③ H-PREVIEW 协议：S1~S5 每个 stage 产出后、送门禁前，Human 裁决
#      continue / revise / reject——PM 角色确认方向，不审技术细节
#   ④ 决策分层原则：技术决策 AI 自主（记入 plan.md 关键决策记录），
#      Human 只裁决产品需求/范围变更/最终验收；提问白名单见 fw-router
#   ⑤ hw-adjacent 标注扩展三类（direct/stateful/long-running），AC 加
#      关联模块字段；S6 模块冻结前须跑「场景化 DUT 验证」——该模块关联的
#      全部 verify-layer:dut AC 在分支上提前跑
#   ⑥ S3 产出「可交互原型」（UI 项目 HTML demo / 非 UI 项目 CLI 脚本），
#      G3 共签前 Human 亲手操作确认交互流程
#   ⑦ S6 UI/交互模块冻结前加「Human demo 验收」
#   ⑧ S7.dut 的 Human 共签改为「真机操作验收」——按 checklist 逐项亲手
#      操作 DUT 后才可签名，不再仅看证据包
# 迁移：v0.2 下已越过 G2 的存量 feature 按旧语义走完；新 feature 一律按 v0.3。

# ---------- 阶段节点（产物生成）----------
stages:
  S1:
    id: brainstorm                # v0.3：与 S2 调换，先头脑风暴
    skill: fw-brainstorm
    artifacts: [specs/<feature>/design.md, specs/<feature>/prototype/]  # 原型可选（见 fw-brainstorm）
    next: P1                      # H-PREVIEW
  S2:
    id: constitution              # v0.3：基于 design.md 起草
    skill: fw-constitution        # 仅产物生成部分
    requires: [P1.continue]
    artifacts: [constitution.md]
    next: G1
  S3:
    id: specify
    skill: fw-specify             # 仅产物生成部分
    requires: [G1.approved, G2.passed, P2.continue]
    artifacts: [specs/<feature>/spec.md, specs/<feature>/prototype/]  # v0.3：原型强制（UI/交互 feature）
    next: P3
  S4:
    id: plan
    skill: fw-plan
    requires: [G3.signed]         # AI+Human 双签
    artifacts: [specs/<feature>/plan.md]   # 含模块分层 DAG + 接口契约（G4 冻结）+ 关键决策记录（v0.3 强制）
    next: P4
  S5:
    id: tasks
    skill: fw-tasks
    requires: [G4.approved, P4.continue]
    artifacts: [specs/<feature>/tasks.md]  # 任务按模块分组，组序 = DAG 拓扑序（自底向上开发序）
    next: P5
  S6:
    id: implement
    skill: fw-implement           # 逐模块小循环（自底向上，拓扑序）
    mode: module-loop             # ① 开分支 feat/<module-id> ② 模块内 TDD（implementer→task-reviewer→修复≤5）
                                  #    ③ G6.m scoped 审查 ④ 场景化 DUT 验证（v0.3：关联 dut AC 全跑）
                                  #    ⑤ UI/交互模块 Human demo 验收（v0.3）
                                  #    ⑥ 全绿 merge 主线单次提交 → 模块冻结
    requires: [G5.approved, P5.continue]
    artifacts: [src/, tests/, reviews/task-reviews/, reviews/code-reviews/, 主线逐模块 merge 提交]
    next: G6                      # 此处指 G6.final（全模块合并后的轻量终审）
  S7:
    id: verify
    skill: fw-verify
    requires: [G6.approved]       # 即 G6.final 通过
    sequence: [regression, report, dut]   # 主线全量回归 → 汇总报告 → 整机 DUT 试跑，串行
    artifacts:
      regression: [主线全量测试运行结果]                       # G-ADV 测试有效性审查对象
      report:     [specs/<feature>/test-report/TEST-REPORT.md] # G-HUM 交付件（汇总各模块+系统级）
      dut:        [specs/<feature>/dut-evidence/, Human 真机操作 checklist 记录]  # v0.3：双签前 Human 亲手操作
    next: S8
  S8:
    id: compound
    skill: fw-compound
    requires: [S7.passed]
    artifacts: [solutions/<topic>.md]
    terminal: true

# ---------- Human Preview 节点（v0.3，H-PREVIEW 协议）----------
previews:
  P1: { after: S1, target: design.md, focus: 核心问题与目标 / 方案备选与权衡 / 关键决策记录 / 硬件约束 }
  P2: { after: G2, target: constitution.md, focus: Core Principles / Safety Guardrails / Edit Boundaries（仅这三节，技术细节已下沉） }
  P3: { after: S3, target: [spec.md, prototype/], focus: 用户故事 / AC 列表 / 可交互原型亲手操作体验 }
  P4: { after: S4, target: plan.md, focus: 模块 DAG / 接口契约清单 / hw-adjacent 标注 / 关键决策记录 }
  P5: { after: S5, target: tasks.md, focus: 任务分组 / 并行标注 / 总规模 }
# 协议细节见 gates.md §H-PREVIEW；裁决 continue → 流转下一节点；revise/reject → 回上游 stage

# ---------- 门禁节点 ----------
gates:
  G1:
    id: review-constitution
    protocol: G-ADV
    reviewer: agents/adversarial-constitution-reviewer.md
    target: constitution.md
    budget: { reviews: 4, rewrites: 3, final_review: critical-only }
                                  # 3 次改写 + 4 轮审查；第 4 轮只裁决 Critical；
                                  # 终轮仍有 Critical → 强制升级用户（放行或临时加轮），见 gates.md
    on_revise: S2                 # v0.3：章程由 S2 产出
    on_pass: G2
  G2:
    id: constitution-gap-recheck
    protocol: G-ADV
    reviewer: agents/adversarial-gap-checker.md
    target: [constitution.md, design.md]   # 差分模式：依据 brainstorm 结果查缺口
    budget: { reviews: 2, rewrites: 1, final_review: critical-only }
                                  # v0.3：章程基于 design.md 起草，G2 角色由「修订窗口」降为
                                  # 「形式校验 + 兜底」——预期多数情况 NO_GAP 一轮过
    window: 章程最后修订窗口        # G2 是章程唯一可改写的阶段；G2 通过 → 章程冻结（global.constitution_freeze）
    on_revise: S2                 # 回写 → scoped 复审（验证增补 + 复查新缺口）→ 预算内未清则同 G1 升级
    on_pass: P2                   # v0.3：通过后先 H-PREVIEW 再进 S3
  G3:
    id: review-specify
    protocol: G-SIGN              # AI 对抗 + Human 裁决，双签缺一不可
    reviewer: agents/adversarial-spec-reviewer.md
    target: [spec.md, prototype/]  # v0.3：原型纳入共签范围（交互流程须 Human 亲手确认）
    budget: 3
    requires: [P3.continue]
    on_revise: S3
    on_pass: S4
  G4:
    id: review-plan
    protocol: G-ADV
    reviewer: agents/adversarial-plan-panel.md   # 4 persona 并行 panel
    target: plan.md
    budget: 3
    on_revise: S4
    on_pass: S5
  G5:
    id: review-tasks
    protocol: G-ADV
    reviewer: agents/adversarial-tasks-reviewer.md
    target: tasks.md
    budget: 3
    on_revise: S5
    on_pass: S6
  G6:
    id: review-code
    reviewer: agents/adversarial-code-reviewer.md
    G6.m:                          # 逐模块 scoped 审查（S6.m 循环内，每模块一次门禁）
      protocol: G-ADV
      target: [模块分支 diff vs 主线, 该模块接口契约, tasks.md 模块组, constitution.md]
      budget: 3
      hw_gate: |                   # v0.3：场景化 DUT 验证取代单纯 probe
        plan.md 标注 hw-adjacent（direct/stateful/long-running 任一）的模块，
        merge 冻结前必须在分支上跑完该模块关联的全部 verify-layer:dut AC
        （场景化 DUT 验证，见 fw-implement §S6 模块循环 ④）
      ui_gate: |                   # v0.3：UI/交互模块 Human demo 验收
        plan.md 标注 ui-facing 的模块，merge 冻结前必须经 Human 亲手操作 demo 确认
        （见 fw-implement §S6 模块循环 ⑤）
      on_revise: S6（分支内修复 → scoped re-review）
      on_pass: merge 主线单次提交 → 模块冻结（接口锁定）
    G6.final:                      # 全模块合并后轻量全量终审（唯一全量 G6 轮）
      protocol: G-ADV
      target: [主线全量 diff, 模块间接口契约一致性]
      budget: 2
      scope: 只查集成缝隙/接口契约一致性/跨模块错误处理，不重审已冻结模块内部
      on_revise: fix 分支修复 → scoped re-review
      on_pass: S7
  G7:                             # S7 内嵌门禁
    regression: { protocol: G-ADV, reviewer: agents/adversarial-code-reviewer.md, budget: 3 }
    report:     { protocol: G-HUM, deliverable: TEST-REPORT.md, signatory: human }
    dut:        { protocol: G-SIGN, reviewer: agents/dut-verify-witness.md, signatory: ai+human,
                  human_mode: 真机操作验收 }   # v0.3：Human 按 checklist 亲手操作后签名

# ---------- 失败路径 ----------
failure_paths:
  verify_failed:                  # S7 任一层失败 → bug 流水线 → 重入回归
    pipeline: [bug.assess, bug.fix, bug.test]   # 借用 spec-kit bug 扩展语义
    reentry: S7.regression        # 缺陷模块若涉及冻结接口 → 回 S6 重开该模块 mini-cycle（gates.md §G6）
  budget_exhausted:               # 终轮后仍有未解决 Critical
    action: 强制升级用户            # 协议见 gates.md §预算与最终轮：
                                  # ① 显式逐条列出全部未解决 Critical（位置+影响推演，禁止概括）
                                  # ② 用户二选一: 带风险放行(记 APPROVE_WITH_RISK) / 临时增加轮次 K(一次性扩预算)
                                  # ③ 用户亦可自由输入终止工作流
  human_reject:                   # G-SIGN / H-PREVIEW 中 Human 拒绝
    action: 回上游修订 → 重走双签/preview
  preview_reject:                 # v0.3：H-PREVIEW 裁决 revise/reject
    action: 意见回传上游 stage 修订 → 重新 preview

# ---------- 全局规则 ----------
global:
  learnings_hook:                 # 所有门禁审查前自动执行
    agent: agents/learnings-researcher.md
    source: solutions/
    purpose: 检索历史教训注入审查上下文，避免重蹈覆辙
  context_isolation: true         # 门禁 reviewer 一律全新上下文，只喂 artifact+constitution
  reviewer_no_edit: true          # 审查者无编辑权：reviewer ≠ fixer
  decision_layering:              # v0.3 决策分层原则（章程亦应含对应原则条款）
    rule: 技术决策（架构/选型/实现路径/修复方案）AI 自主，决策依据记入 plan.md「关键决策记录」；
          Human 仅裁决三类事项——产品需求与范围变更 / 最终验收 / 章程修订；
          工作流遇技术问题禁止向 Human 提问，由 AI 自主决策并承担审查责任
    ask_whitelist:                # fw-router 唯一允许向 Human 提问的场景
      - H-PREVIEW 裁决（continue/revise/reject）
      - G-SIGN / G-HUM 的 Human 签名环节
      - 预算耗尽强制升级（带风险放行 / 临时加轮 / 终止）
      - 产品需求与范围变更确认
      - constitution-challenge 例外裁决
  module_freeze:                  # 模块冻结纪律（V 模型：自底向上逐模块固定）
    condition: G6.m APPROVE + 模块测试全绿 +（hw-adjacent）场景化 DUT 验证通过
               +（ui-facing）Human demo 验收通过 → merge 主线单次提交 → 冻结
    rule: 冻结模块公共接口锁定，下游模块不得静默更改；确需变更 → 重开该模块 mini-cycle
          （分支 → 实现 → G6.m → （场景化 DUT/demo 验收）→ merge）+ 受波及下游模块全量回归，两者缺一不可
    state_record: 每模块冻结记入 .fusion-state.yaml history（node: S6.<module-id>, merge_commit, at）
  constitution_freeze:            # 章程冻结（窗口语义）
    from: G2.pass                 # G2（章程缺口复查）是章程最后修订窗口
    rule: 进入 S3 起任何 stage/gate/reviewer/fixer 不得修改 constitution.md；
          G3+ 全部门禁只裁决"交付件是否符合章程"——冲突时修交付件，永远不改章程
    challenge: 若审查认定章程本身有缺陷 → 标注 constitution-challenge 强制升级用户，
               由用户裁决（用户授权的越窗修订 = 带版本递增的例外操作，且须复核已过门禁受波及产物；
               agent 无权自行执行）
  signature_format: 见 gates.md §sign_off
```

## 状态持久化

当前状态写入 `specs/<feature>/.fusion-state.yaml`，每节点流转时更新：

```yaml
feature: 001-feature-name
current: G3
history:
  - { node: S1, status: done,   at: 2026-10-13T10:00 }
  - { node: P1, status: continue, at: 2026-10-13T10:10 }
  - { node: S2, status: done,   at: 2026-10-13T10:40 }
  - { node: G1, status: pass,   rounds: 1, at: 2026-10-13T11:00 }
  - { node: G2, status: pass,   rounds: 1, at: 2026-10-13T11:10 }
  - { node: P2, status: continue, at: 2026-10-13T11:15 }
pending_notes:               # 跨节点移交（见下）
  - "G1-R2 Minor N-2: 显示舍入模式在 spec 层固定（移交 S3）"
```

`fw-router` 每次被触发时：读 `.fusion-state.yaml` → 对照本文件 → 调度下一个节点。

### pending_notes — 跨节点移交机制

门禁审查产生的**不阻塞但需下游处理**的发现（典型：Minor 级 findings、复审新观察）通过 `pending_notes` 移交：

- **写入**：门禁通过时，把不阻塞 findings 摘要为一条 note（格式：`<来源门禁-轮次> <级别>: <事项>（移交 <目标节点>）`）
- **消费**：目标节点的 stage 技能开工时必须读取并逐条处理——采纳（纳入产物）、显式拒绝（注明理由）或再次移交；处理结果记入产物或审查记录
- **清理**：notes 被处理后从列表移除；feature 终态（S8 完成）时列表应为空，残留项在 compound 阶段汇总提醒
- **约束**：pending_notes **不承载阻塞问题**——Critical/Important 未解决时门禁不得放行，与本机制无关
