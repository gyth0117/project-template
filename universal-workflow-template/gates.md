# gates.md — 四级门禁协议规范

所有 G 节点（门禁）与 P 节点（Human 预览）的实现规范。节点拓扑与预算见 [WF.md](WF.md)；profile 注册或增强的门禁同等遵守本规范。

## 总则（适用于所有门禁，含 profile 注册/增强的门禁）

1. **上下文隔离**：门禁 reviewer 一律以**全新上下文**的 subagent 派发（TRAE 中用 Task 工具），输入**仅包含**：被审 artifact 全文 + constitution.md +（G-ADV 时）learnings 检索结果。**绝不携带**生成过程的主对话历史——防止锚定与自我辩护。
2. **审查者无编辑权**：reviewer 只产出审查报告，不修改任何文件。修复由上游 stage 的执行者完成（reviewer ≠ fixer 分离）。
3. **对抗立场**：reviewer 的目标是**找茬而非放行**。prompt 模板统一要求：先假设 artifact 有错，逐条攻击。
4. **裁决两级**：`APPROVE` / `REVISE`，附 findings 分级：
   - **Critical**：不修复则不能放行（阻塞）
   - **Important**：应当修复，可带意见放行（需 Human 知情）
   - **Minor**：锦上添花，仅记录
5. **知识注入**：每次门禁开始前，先派 `agents/learnings-researcher.md` 检索 `solutions/`，将命中教训注入 reviewer 上下文（无 solutions/ 时跳过，不报错）。
6. **章程冻结（constitution freeze）**：G2 通过（进入 S3）后，`constitution.md` 在本 feature 内**不可修改**。G3 及之后所有门禁的章程角色是**固定标尺**——只裁决"当前交付件是否符合章程"，findings 一律指向交付件；**禁止**以"章程需要改"作为放行条件或修复手段。若 reviewer 认定章程本身有缺陷：标注 `constitution-challenge` 升级 findings 并**强制呈报用户**，由用户裁决（用户授权的越窗修订属例外操作：版本递增 + 复核已过门禁的受波及产物；agent 不得自行改写章程）。
7. **profile 扩展门禁**：profile 经 manifest 注册的门禁、以及经扩展点增强的核心门禁，与本节全部总则**同等适用**。uw-router 派发此类门禁时，须按 manifest 声明将对应扩展文档**完整内联**进 reviewer 上下文，行首标注 `[profile <id> 增量]`；扩展文档与核心定义冲突时，扩展文档优先（更具体者胜）。**禁止**注入未激活 profile 的任何内容。

---

## H-PREVIEW — Human 预览门禁（2.0 新增）

适用：P1~P5（见 WF.md `previews:` 节）。**不是技术审查**——是 Human 对阶段性交付件的快速确认，把"用户意图偏差"拦截在最早可能的位置。

### 设计意图

对抗审查（G-ADV）解决"做得对不对"，H-PREVIEW 解决"做的是不是用户要的"。两者正交：技术正确的 spec 仍然可能偏离用户真实意图。预览节点放在每个重资产产出之后，让用户用最小成本（看摘要、亲手操作原型）做方向裁决。

### 流程

```
stage 产物完成
    ↓
AI 用 AskUserQuestion 呈递：
  ① 一句话摘要（本阶段产出了什么）
  ② focus 要点逐条（按 WF.md previews 节点定义的 focus 逐项概述）
  ③ 裁决选项：continue | revise | reject
    ↓
continue → 写 .fusion-state.yaml P 节点（status: continue）→ 放行下一节点
revise   → 记录 Human 意见原文 → 回 stage 修订 → 重新呈递（计入 preview 轮次）
reject   → 中止本 feature，与用户重新对齐方向
```

### 规则

- **不审技术细节**：P 节点不替代 G 门禁。Human 只需判断方向与体验，技术正确性由 G-ADV/G-SIGN 保证。
- **意见原文留痕**：revise 时 Human 的意见逐字记入 `.fusion-state.yaml` 对应 P 节点的 `note` 字段。
- **连续 3 次 revise 暂停**：同一 P 节点连续 3 次 revise 后，暂停流程与用户对齐——反复 revise 说明需求理解有根本偏差，继续迭代产物是浪费。
- **技术意见仅供参考**：preview 中 Human 提出的技术实现意见，AI 可采纳亦可不采纳；**未采纳的必须记入 plan.md「关键决策记录」**（含理由），防止口头意见湮没。
- **预算独立**：P 节点不消耗 G 门禁预算；revise 轮次无硬上限，但受"连续 3 次暂停"约束。

---

## G-ADV — AI 对抗门禁

适用：G1、G2、G4、G5、G6.m、G6.final、S7.regression 审查，及 profile 注册的同协议门禁。

### 流程

```
[learnings-researcher 检索]
        ↓
派发对抗 reviewer（全新上下文，附审查 agent 定义 + artifact + constitution + learnings）
        ↓
产出审查报告（reviews/<gate>-round<N>.md）+ 裁决
        ↓
APPROVE → 写 sign_off → 放行下一节点
REVISE  → findings 回传上游 stage 执行者修复
              ↓
        scoped re-review（若为修复轮）：只验证上轮 findings 是否解决 + 修复 diff 是否引入新问题，
        不重审未触及部分。再 REVISE 则计入预算，直至终轮。
        ↓
终轮（critical-only，若该门禁启用）→ 只裁决 Critical 是否清零（§预算与最终轮）
终轮仍有 Critical → 强制升级用户（§预算与最终轮）
```

### 预算与最终轮（final-round focus）

预算由 WF.md 各 gate 的 `budget` 字段定义：`reviews: N`（审查轮上限，含首轮）与 `rewrites: M`（改写次数上限，恒为 N-1——**每次改写后必须有复审验证**，不允许"改完直接放行"）。当前配置：G1 = 4 轮审查 / 3 次改写；**G2 = 2 轮 / 1 次改写**（2.0：G2 角色降为形式校验+兜底——S1 design.md 已经 P1 预览，章程起草基于确认过的设计文档，深度对抗在 G1 完成）；G4/G5 = 3 轮；G6.m = 3 轮（模块 scoped diff 小、收敛快）；G6.final = 2 轮。

**最终轮 critical-only**（`final_review: critical-only` 的门禁，当前为 G1/G2）：

- 最后一轮不再报告新的 Important / Minor（此前已报的记录在案），只裁决两件事：① 上轮全部 Critical 是否解决 ② 改写是否引入新 Critical
- 目的：收敛——末期不再纠缠次要问题，把剩余注意力全部用于确认无阻塞缺陷

**强制升级（mandatory escalation）**：终轮结束后仍有未解决 Critical 时：

1. 必须向用户**显式逐条列出**每一条未解决 Critical（位置 + 不放行会在哪一层怎么炸的影响推演），禁止概括、省略或软化措辞
2. 用户二选一：
   - **带风险放行**：sign_off 记 `verdict: APPROVE_WITH_RISK`，附 `risk_ref` 引用对应 findings 条目
   - **临时增加轮次**：用户指定追加轮数 K，本 feature 该门禁预算临时扩为 reviews N+K（一次性生效，不修改 WF.md 全局配置）
3. 用户亦可自由输入终止工作流

### 审查报告格式（reviews/<gate>-round<N>.md）

```markdown
# [GATE_ID] 审查报告 · Round N

## 裁决
APPROVE | REVISE

## 发现
### Critical
- C-1 [位置] 问题描述 → 建议修复方向
### Important
- I-1 ...
### Minor
- M-1 ...

## 覆盖声明
已检查维度：<逐项列出审查 agent 定义中要求的检查维度>

## 签名
reviewer: <agent 文件名>  |  context: fresh  |  at: <ISO8601>
```

---

## G6 — 逐模块代码审查（G6.m）与全量终审（G6.final）

> G6 拆为两级：G6.m 在 S6 模块循环内逐模块执行（scoped），G6.final 在全模块合并后执行一次（轻量全量）。基础协议均沿用 G-ADV，本节只定义增量规则。

### G6.m — 模块级门禁（每模块一次，budget 3）

```
S6.m 循环内（模块 DAG 拓扑序，自底向上）：
  ① 分支 feat/<module-id> 上完成模块 TDD（单测 + 实现 + 与已并入下层模块的集成测试）
  ② 派发对抗 reviewer（全新上下文）：
     输入 = 模块分支 diff vs 主线 + 该模块接口契约（plan.md 冻结版）
            + tasks.md 该模块组 + constitution.md + learnings
     报告 → reviews/review-code-<module-id>-round<N>.md
  ③（profile 扩展步骤，若有）：manifest 经 extra_freeze_condition 声明的模块级额外
     冻结条件须满足（对应模块在 plan.md 中按 profile 词表标注）——未满足不得 merge
  ④（ui-facing 模块）：plan.md 标注 ui-facing 的模块，merge 前须 Human demo 验收
     （WF.md G6.m.ui_gate）——AI 启动可运行 demo，Human 亲手操作确认交互符合预期，
     验收意见记入 .fusion-state.yaml 对应 S6.<module-id> 条目
  ⑤ APPROVE + 模块测试全绿 +（如适用）额外冻结条件满足 +（如适用）Human demo 验收通过
     → merge 主线（单次 Conventional Commit，feat(<module-id>): ...）→ 模块冻结
```

**审查范围纪律**：只审本模块分支 diff 与其接口契约符合性；发现**下游/其他模块**的问题记 observations 移交，不阻塞本模块（范围外问题在对应模块的 G6.m 或 G6.final 解决）。

**模块冻结语义**：
- 冻结 = 公共接口锁定 + 主线存在该模块的独立 merge 提交 + `.fusion-state.yaml` 记录 `S6.<module-id>` 条目（merge_commit、at）
- 下游模块**不得静默更改**冻结接口；确需变更 → 重开该模块 mini-cycle（①~⑤ 全走）+ 受波及下游模块全量回归，**两者缺一不可**
- 禁止"顺手修复"冻结模块内部缺陷——走上述 mini-cycle，或在 G6.final/S7 记 findings 后统一处理

**失败路径**：REVISE → 分支内修复 → scoped re-review（只验 findings + 修复 diff 无新破坏）；预算耗尽 → 强制升级用户（§预算与最终轮）。

### G6.final — 全量轻量终审（budget 2）

全模块合并后、S7 前执行**唯一一次全量审查**：

- **scope 限制**：只查 ① 模块间集成缝隙（接线、参数传递、错误传播）② 接口契约一致性（实现 vs plan.md 冻结契约）③ 跨模块错误处理与资源流转——**不重审**已冻结模块内部（G6.m 已覆盖）
- 输入：主线全量 diff（自 S6 起点基线）+ plan.md 接口契约集 + constitution.md
- 报告 → `reviews/review-code-final-round<N>.md`
- REVISE → fix 分支修复 → scoped re-review；通过 → `sign_off` 汇总记 `G6.final` + 各模块 `G6.m` 索引 → S7

---

## G-SIGN — AI + Human 共签门禁

适用：G3（review specify）及 profile 注册的同协议门禁。**双签缺一不可**。

### 流程

```
① AI 侧：对抗审查（同 G-ADV 流程）→ 产出 findings + AI 签名块（verdict 可为 recommend-approve / recommend-revise）
        ↓
② 呈递 Human：用 AskUserQuestion 呈递 findings 摘要（Critical/Important 逐条），
   Human 选择：approve | reject | approve-with-comments
        ↓
approve     → Human 签名块写入 → 双签完成 → 放行
reject      → 回上游 stage 修订 → 重走 ①②（AI 审查 + Human 裁决，重新双签）
预算耗尽    → 升级 Human 决策
```

### 规则

- AI verdict 与 Human verdict **独立**：AI recommend-approve 而 Human reject 时，以 Human 为准（AI recommends, human decides）。
- 双签完成前，artifact 视为草稿；下游 stage 必须校验 `sign_off.human.verdict == approved` 才能开工。
- Human 签名字段由 TRAE AskUserQuestion 交互结果回填，附 Human 意见原文。
- **（2.0）profile 注册的共签门禁前置条件**：profile 经 manifest 注册的 G-SIGN 门禁（如 hw-test 的 G7.dut），Human 签名的**前置条件是实机操作验收**——Human 必须亲手按 checklist 操作真实对象并逐项确认，不得仅凭 AI 证据摘要签名。Human 操作中发现的问题记录为 finding，按流程回上游修复。具体操作 checklist 由 profile 的 stage/gate 扩展文档定义。

---

## G-HUM — Human 交付件审查门禁

适用：S7.report（汇总测试报告交付件）及 profile 注册的同协议门禁。**Human 是唯一签发者，AI 不签名**。

### AI 的职责（准备交付件，不裁决）

按 `templates/test-report-template.md` 产出：

```
specs/<feature>/test-report/
├── TEST-REPORT.md    # Human 审查主对象
├── coverage.txt      # 覆盖率原始输出
└── results.json      # 机器可读结果（后续验证步骤引用）
```

TEST-REPORT.md 固定章节：**概要**（PASS/FAIL/SKIP 统计）→ **覆盖矩阵**（每条 AC → 对应用例）→ **失败用例分析** → **已知限制与跳过项** → **建议 Human 重点关注项** → **Human 审查 checklist**（附在尾部；2.0：含实机操作 checklist 槽位，供 profile 填充）。

### Human 的职责（审查 + 签发）

用 AskUserQuestion 呈递报告要点，Human 按 checklist 审查：覆盖矩阵是否映射全部 AC / 边界情况 / 断言质量 / 报告与代码一致性 / （profile 填充时）实机操作项。verdict 写入 `sign_off.human`。

---

## §sign_off — 签名持久化格式

写入被审 artifact 的 YAML frontmatter（或证据包的 `sign-off.yaml`）：

```yaml
sign_off:
  gate: review-specify            # WF.md 中的 gate id
  protocol: G-SIGN                # G-ADV | G-SIGN | G-HUM | H-PREVIEW
  ai:                             # G-HUM / H-PREVIEW 无此块
    verdict: recommend-revise     # APPROVE | REVISE | recommend-approve | recommend-revise
    reviewer: adversarial-spec-reviewer
    rounds: 2                     # 消耗的对抗轮数
    findings_ref: reviews/review-specify-round2.md
    signed_at: 2026-08-16T10:20:00
  human:                          # 仅 G-SIGN / G-HUM / H-PREVIEW
    verdict: approved             # approved | rejected | approved-with-comments | continue | revise
    name:
    comment:
    signed_at:
```

机器校验规则（uw-router 执行）：

| 协议 | 放行条件 |
|------|---------|
| H-PREVIEW | `.fusion-state.yaml` 对应 P 节点 `status == continue`（revise 不计入放行；连续 3 次 revise 须见暂停对齐记录） |
| G-ADV | `ai.verdict ∈ {APPROVE, APPROVE_WITH_RISK}`（后者必须存在用户放行记录 + risk_ref 引用 findings） |
| G-SIGN | `ai.verdict ∈ {recommend-approve}` 且 `human.verdict ∈ {approved, approved-with-comments}`（profile 注册的共签门禁另须满足其声明的 Human 操作前置条件，如实机操作验收记录存在） |
| G-HUM | `human.verdict ∈ {approved, approved-with-comments}`（AI 无签名权） |
