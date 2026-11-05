# hw-test 扩展 · S5 tasks

> 本文件由 manifest `stage_extensions.S5` 声明引入；与核心定义（SKILL.md/WF.md/gates.md）同等效力，冲突时本文件优先。

## 拆解规则增量

- **场景化 DUT 验证任务随模块组列出**（核心「领域验证任务分组规则」的本 profile 具体化）：verify-layer:dut 的 AC 按 modules 字段归属到对应模块组，在该模块组任务末尾列出场景化 DUT 验证任务条目：

```markdown
## Module Group N: [module-id]（L1 物理/驱动，hw-adjacent:direct）

- [ ] T0xx 实现 ...
- [ ] T0xx 场景化 DUT 验证：编写/更新 dut-testcases.yaml 中 modules 含本模块的用例并在分支真机执行通过 → specs/<feature>/dut-testcases.yaml（对应 AC-3）
```

- **整机 DUT 验证单列 Phase，指向 S7.dut**：

```markdown
## Phase N: HW DUT 整机验证（不在 S6 主循环执行，S7.dut 执行）

- [ ] T0xx 配置 dut-config.yaml（串口/固件版本）→ specs/<feature>/dut-config.yaml
- [ ] T0xx 核对 dut-testcases.yaml 全集覆盖全部 verify-layer:dut AC
```

- 后续 Phase 编号相应顺延（如 Polish 为 Phase N+1）

## 模块组增量

- 模块组标题示例恢复 hw-adjacent 三类标注：`## Module Group 1: [module-id]（L1 物理/驱动，hw-adjacent:direct）`
- hw-adjacent 模块组的**冻结判据**增量（对应 manifest G6.m extra_freeze_condition）：组内任务全勾 + 模块测试全绿 + G6.m APPROVE + **关联 dut AC 场景化用例分支真机通过**（`hw-adjacent:direct` 另须 **DUT probe 冒烟通过**）
