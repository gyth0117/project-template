---
sign_off:
  gate: review-tasks
  protocol: G-ADV
  ai:
    verdict: pending
    reviewer: adversarial-tasks-reviewer
    rounds: 0
    findings_ref:
    signed_at:
---

# Tasks: [FEATURE NAME]

**Input**: plan.md + spec.md | **粒度**: 单任务单 session 可完成并自验

## 格式: `[ID] [P?] [US?] 描述 + 精确文件路径 + 依赖`

- **[P]**: 可并行（不同文件、无依赖）
- **[US]**: 所属用户故事
- 测试任务先于实现任务（TDD）
- **模块组（v0.2）**：任务按模块分组，组序 = plan.md 模块 DAG 拓扑序（自底向上）；每组自含该模块单测 + 实现 + 与已并入模块的集成/mock——组完成即模块可冻结（S6.m + G6.m + merge）

## Module Group 1: [module-id]（L1 物理/驱动，hw-adjacent）

**Goal**: [模块交付什么] | **冻结判据**: 组内任务全勾 + 模块测试全绿 + G6.m APPROVE +（hw-adjacent）DUT probe 冒烟通过

### Tests（先写，先失败）
- [ ] T001 [P] [US1] [测试描述] → tests/unit/test_[name].py（覆盖 AC-1）

### Implementation
- [ ] T002 [US1] [实现描述] → src/[精确路径]（depends: T001）

### Integration（与已并入下层模块）
- [ ] T003 [集成/mock 测试描述] → tests/mock/test_[name].py（depends: T002）

## Module Group N: [module-id]（按拓扑序依次列出）

[同上结构]

## Phase N: HW DUT 验证准备（不在 S6 主循环执行）

- [ ] T0xx 编写 dut-testcases.yaml 用例（覆盖 AC-3）→ specs/<feature>/dut-testcases.yaml
- [ ] T0xx 配置 dut-config.yaml（串口/固件版本）→ specs/<feature>/dut-config.yaml

## Phase N+1: Polish

- [ ] T0xx [P] 文档更新 → docs/

## Dependencies & Execution Order

- 模块组按 DAG 拓扑序串行推进（同层无依赖组可并行开发分支，merge 串行）
- [依赖边清单 + 并行组清单 + 模块组 ↔ DAG 对齐声明]

## Notes

- 每模块：分支 feat/<module-id> 上开发 → G6.m 通过 → merge 主线**单次** Conventional Commit（feat(<module-id>): ...）→ 模块冻结（接口锁定）
- 模块内每任务完成后勾选；冻结模块接口变更须重开 mini-cycle + 下游回归（gates.md §G6）
- ESCALATE 标记：修复 5 轮未过的任务跳过并汇总升级（该模块不得 merge）
