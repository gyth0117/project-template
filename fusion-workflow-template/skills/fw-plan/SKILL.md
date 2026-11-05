---
name: fw-plan
description: 阶段 S4 + 门禁 G4。从 spec.md 生成实施计划 plan.md，过四 persona 对抗 panel（CEO/设计/工程/DX）。前置：G3 已双签。
---

# fw-plan — 计划生成与对抗 Panel（S4 + G4）

## S4 产物生成

1. 输入：`specs/<feature>/spec.md`（校验 G3 双签有效）+ constitution.md + design.md
2. 读 `.fusion/templates/plan-template.md`
3. 可选研究富化（借 CE ce-plan 思路，按需派发，不强制全跑）：
   - `repo-research-analyst` 语义：扫描现有代码结构、约定、可复用模块
   - `architecture-strategist` 语义：架构一致性、边界、依赖方向
   - 涉及数据/迁移时：`data-integrity-guardian` 语义预检
4. 产出 `specs/<feature>/plan.md`：技术上下文 / 架构与文件结构 / **模块分层 DAG 与接口契约（v0.2 强制章节）** / 分层测试策略（明确哪些 AC 走 mock、unit、DUT 及对应测试基建）/ 宪章符合性检查 / **关键决策记录（v0.3 强制章节）** / 复杂度追踪
5. **分层测试策略是本计划强制章节**——S7 系统级验证的执行依据
6. **模块分层 DAG 与接口契约是本计划强制章节（v0.2）——自顶向下拆解，G4 通过即冻结**：
   - **分层 DAG**：按项目实际分层（典型：L1 物理/驱动 → L2 协议/解析 → L3 域逻辑 → L4 编排 → L5 入口/UI），标注每模块依赖边与拓扑序；DAG 无环、无孤儿（G4 审查项）
   - **每模块接口契约**：公共 API 签名、输入输出数据类型、错误/异常契约、对应 AC 映射——S6.m 逐模块开发与 G6.m 审查的基准
   - **hw-adjacent 标注（v0.3 扩展为三类，可多标）**：
     - `hw-adjacent: direct`——直接触碰硬件（串口/GPIO/传感器驱动、设备 IO）
     - `hw-adjacent: stateful`——涉及硬件状态变化（热插拔、设备切换、连接恢复、断电重连）
     - `hw-adjacent: long-running`——涉及长时运行/资源累积（内存、句柄、队列、后台线程生命周期）
     - 标注任一类型的模块，S6.m 冻结前须通过**场景化 DUT 验证**（跑完该模块关联的全部 verify-layer:dut AC，见 fw-implement）
   - **ui-facing 标注（v0.3 新增）**：直接向用户呈现界面或交互路径的模块（UI 组件、CLI 交互层、报表呈现）。标注后 S6.m 冻结前须通过 **Human demo 验收**（见 fw-implement）
   - 拓扑序即自底向上开发序：下层模块先行实现冻结，上层模块只依赖已冻结接口
7. **关键决策记录是本计划强制章节（v0.3，决策分层原则落地）**：
   - S4 及后续 S6 中的所有技术决策（架构、选型、实现路径、修复方案）由 AI 自主裁决，**禁止向 Human 提问**（提问白名单见 fw-router）
   - 每条决策记录格式：`决策 + 依据 + 被否选项`；S6 中新增的决策在本文件追加（mini-cycle 时同步更新）
   - H-PREVIEW 中 Human 提出的技术意见若未采纳，须在此注明取舍理由

## G4 对抗 Panel（G-ADV，预算 3）

fw-router 按 `.fusion/agents/adversarial-plan-panel.md` 派发。**panel 内含 4 个 persona 串行透镜**（借 gstack autoplan 流水线，改造为对抗立场）：

| Persona | 攻击面 |
|---------|--------|
| CEO 透镜 | 范围蔓延 / 价值错位 / 与章程战略冲突 |
| 设计透镜 | 交互与状态设计缺陷 / 硬件 UX 盲点 / **ui-facing 模块漏标（v0.3）** |
| 工程透镜 | 架构耦合 / 数据流断裂 / 边界情况 / 测试方案可执行性 / **模块 DAG 有环或孤儿 / 接口契约不完备（缺签名、错误契约、AC 映射）/ hw-adjacent 三类漏标（v0.3：direct/stateful/long-running）/ 关键决策记录空缺或缺「被否选项」（v0.3）** |
| DX 透镜 | 上手成本 / 验证路径太长 / 反馈回路慢 |

产出合并报告（findings 按 persona 分节 + 汇总消重）。

REVISE → 本技能修订 plan.md → scoped re-review。轮数耗尽 → fw-router 升级。

## 完成标志

plan.md 存在且 `sign_off.ai.verdict == APPROVE`（sign_off 写入 plan.md frontmatter）。
