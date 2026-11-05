# hw-test 扩展 · S6 implement

> 本文件由 manifest `stage_extensions.S6` 声明引入；与核心定义（SKILL.md/WF.md/gates.md）同等效力，冲突时本文件优先。

## 循环第④步具体化（profile 声明的额外放行步骤）

```
④ 硬件亲和模块（plan.md 标注 hw-adjacent 三类之一）:
   分支上场景化 DUT 验证必须通过——
   spec.md 中 verify-layer:dut 且 modules 含本模块的全部 AC 场景化用例
   在分支真机执行通过（dut_test_runner.py 按用例过滤执行，
   证据归档 specs/<feature>/dut-evidence/<case-id>/）；
   hw-adjacent:direct 类另须 DUT probe 冒烟通过
   （.fusion/profiles/hw-test/scripts/dut/dut_probe.py + 最小真机链路用例）
   ——对应 manifest 的 G6.m extra_freeze_condition；未通过不得 merge 冻结
```

- 拓扑序示例具体化：L1 物理/驱动（hw-adjacent:direct 主要分布层）
- mini-cycle 路径恢复为：分支 → 实现 → G6.m → **场景化 DUT 验证**（direct 类含 probe）→ merge（hw-adjacent 模块）
- 场景化 DUT 证据（按用例归档的证据包；direct 类含 probe.json）随模块组一并供 G6.m reviewer 核对（见 gate_extensions.G6 增量）
- 真机安全：涉及固件烧录、DUT 断电重启、供电切换等操作前必须向用户确认（manifest `ask_whitelist_append`：真机安全风险确认）
