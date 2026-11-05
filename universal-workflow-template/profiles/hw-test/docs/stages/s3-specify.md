# hw-test 扩展 · S3 specify

> 本文件由 manifest `stage_extensions.S3` 声明引入；与核心定义（SKILL.md/WF.md/gates.md）同等效力，冲突时本文件优先。

## verify-layer 词表增量（本 profile 追加取值）

- `dut`：真机 DUT 验证——**场景化用例随所属模块组在 S6 分支执行**（AC 必须填写 modules 字段，标明归属模块）；**整机全集在 S7.dut 复跑**；AC 必须写明可观察判定信号

AC 的 verify-layer 标注在本 profile 下取值范围为 `mock | unit | dut`。

## AC 书写要求增量

- **涉及硬件行为的 AC 必须写明 DUT 上可观察的判定信号**（串口输出、状态灯、响应时序等）——缺信号的 dut 层 AC 无法在 S6/S7.dut 执行
- **verify-layer:dut 的 AC 必须填写 modules 字段**（S3 用语义化占位如 `串口驱动`、`固件升级`，S4 回填正式模块编号）——缺 modules 的 dut AC 无法归属模块组执行场景化验证 = G3 Critical（核心规则）
- 参数冻结表必填（核心规则）：串口参数、超时、重试次数、上电就绪时间等硬件参数必须进冻结表，孤儿参数 = G3 Critical

## 模板增量（在 spec-template 对应位置补充）

- AC 示例行：`**AC-3** *(verify-layer: dut)* — **Given** ..., **When** ..., **Then** [DUT 可观察判定信号: 串口输出/状态/时序]　**modules**: [串口驱动]`
- Edge Cases 示例：`[错误场景: DUT 无响应/超时/断电恢复] → 对应 AC-ID`
