# hw-test 扩展 · S4 plan

> 本文件由 manifest `stage_extensions.S4` 声明引入；与核心定义（SKILL.md/WF.md/gates.md）同等效力，冲突时本文件优先。

## 模块标注增量（本 profile 追加 module_annotation 取值，三类）

- `hw-adjacent:direct`：直接触碰硬件的模块（串口/GPIO/传感器驱动等）；冻结前须**分支上 DUT probe 冒烟通过** + 关联 dut AC 场景化用例通过
- `hw-adjacent:stateful`：经驱动间接持有硬件状态的模块（连接管理/会话/缓冲区等）；冻结前须**关联 dut AC 场景化用例通过**（状态迁移路径覆盖）
- `hw-adjacent:long-running`：长时间运行占用硬件资源的模块（采集循环/监控等）；冻结前须**关联 dut AC 含时长/资源场景化用例通过**

plan.md 模块表中恢复 **hw-adjacent 标注列**（三类取值）；触碰硬件或依赖硬件行为的模块**必须标注到具体子类**——漏标或标错子类 = G4 增量检查项。

三类标注的冻结条件以 manifest `state_machine.gates.G6.m.extra_freeze_condition` 为准；子类判断不确定时按更严格子类处理并记入 plan 关键决策记录。

## AC modules 回填增量

- verify-layer:dut 的 AC 在 S3 写的语义化占位（如 `串口驱动`）必须在本阶段回填为正式模块编号——漏回填 = G4 Critical（核心规则）
- 回填时核对 dut AC 归属模块的 hw-adjacent 子类标注是否一致（dut AC 归属模块通常应为三类之一）

## 分层 DAG 示例具体化

L1 层在本 profile 下典型为**物理/驱动**层（串口/GPIO/传感器驱动），即 hw-adjacent:direct 模块的主要分布层。

## 分层测试策略表增量

| AC | verify-layer | 关联模块 | 测试基建 | 执行环境 | 备注 |
|----|--------------|---------|---------|---------|------|
| AC-3 | dut | M1 | dut-testcases.yaml + `.fusion/profiles/hw-test/scripts/dut/` | 真机 + 串口 | 判定信号: [串口输出/时序] |

verify-layer:dut 的 AC 行按上表补齐；覆盖矩阵遗漏 = G4 Critical（核心规则不变）。

## Project Structure 增量

```text
tests/
└── dut/        # DUT 测试清单与驱动配置（场景化用例在 S6 分支执行；整机全集在 S7.dut 复跑，不跑在 CI）
```
