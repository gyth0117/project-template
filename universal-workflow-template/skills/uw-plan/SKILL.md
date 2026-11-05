---
name: uw-plan
description: 阶段 S4 + 门禁 G4。从 spec.md 生成实施计划 plan.md，过四 persona 对抗 panel（ARCH/PERF/SEC/DATA）。前置：G3 已双签。
---

# uw-plan — 计划生成与对抗 Panel（S4 + G4）

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S4` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；模块标注词表追加取值与领域分层示例通常由此提供）。

## S4 产物生成

1. 输入：`specs/<feature>/spec.md`（校验 G3 双签有效）+ constitution.md + design.md
2. 读 `.fusion/templates/plan-template.md`
3. 可选研究富化（借 CE ce-plan 思路，按需派发，不强制全跑）：
   - `repo-research-analyst` 语义：扫描现有代码结构、约定、可复用模块
   - `architecture-strategist` 语义：架构一致性、边界、依赖方向
   - 涉及数据/迁移时：`data-integrity-guardian` 语义预检
4. 产出 `specs/<feature>/plan.md`：技术上下文 / 架构与文件结构 / **模块分层 DAG 与接口契约（强制章节）** / **关键决策记录（强制章节，见下）** / 分层测试策略（明确每条 AC 走哪一验证层及对应测试基建；验证层词表可由 profile 扩展）/ 宪章符合性检查 / 复杂度追踪
5. **分层测试策略是本计划强制章节**——S7 系统级验证的执行依据
6. **模块分层 DAG 与接口契约是本计划强制章节——自顶向下拆解，G4 通过即冻结**：
   - **分层 DAG**：按项目实际分层（典型：L1 基础/适配 → L2 协议/解析 → L3 域逻辑 → L4 编排 → L5 入口/UI），标注每模块依赖边与拓扑序；DAG 无环、无孤儿（G4 审查项）
   - **每模块接口契约**：公共 API 签名、输入输出数据类型、错误/异常契约、对应 AC 映射——S6.m 逐模块开发与 G6.m 审查的基准
   - **模块标注**（2.0）：每模块按合并视图的 `module_annotation` 词表标注。核心词表含 **`ui-facing`**——直接与用户交互的模块（UI 组件、CLI 交互层）；此类模块在 G6.m merge 前须 Human demo 验收（WF.md `G6.m.ui_gate`）。profile 追加的标注词表（如 hw-adjacent）按其扩展文档执行。**漏标 = G4 Critical**
   - 拓扑序即自底向上开发序：下层模块先行实现冻结，上层模块只依赖已冻结接口
7. **关键决策记录（强制章节，2.0 新增）**：承接 design.md 的关键决策，补充技术层决策。每条记录：决策 + 依据 + 被否选项。**preview 阶段（P1~P3）Human 提出但未被采纳的技术意见必须收录于此**（含未采纳理由，gates.md §H-PREVIEW）
8. **AC modules 回填**：将 spec.md 各 AC 的语义化 modules 占位替换为本计划分配的正式模块编号

## G4 对抗 Panel（G-ADV，预算 3）

uw-router 按 `.fusion/agents/adversarial-plan-panel.md` 派发。**panel 内含 4 个 persona 并行独立审查**（借 CE ce-plan 四专家模式 + gstack autoplan 流水线，改造为对抗立场；详细攻击面见 agent 定义）：

| Persona | 攻击面摘要 |
|---------|-----------|
| ARCH（架构） | 模块边界与耦合 / 循环依赖 / 接口契约完备性 / 分层结构是否支撑测试策略 / **ui-facing 等词表标注漏标** / **关键决策记录完备性（含未采纳 Human 意见）** |
| PERF（性能） | 阻塞与超时策略 / 资源增长 / 时间语义 / 假设不成立时的退化路径 |
| SEC（安全） | 外部输入攻击面 / 输入验证与资源上界 / 注入面 / 失效模式安全性 |
| DATA（数据完整性） | 写入原子性 / 命名与配对一致性 / 时间戳同源性 / 可审计对账 |

（若 profile 声明 `gate_extensions.G4`，router 派发时内联该增量。）

产出合并报告（findings 按 persona 分节 + 汇总消重）。

REVISE → 本技能修订 plan.md → scoped re-review。轮数耗尽 → uw-router 升级。

## 完成标志

plan.md 存在且 `sign_off.ai.verdict == APPROVE`（sign_off 写入 plan.md frontmatter）。G4 通过后 → P4 预览（focus = 模块 DAG / 接口契约清单 / 模块标注 / 关键决策记录），P4.continue 后进入 S5。
