# hw-test 增量 · G7.regression

> 本文件由 manifest `gate_extensions.G7.regression` 声明引入；与 adversarial-code-reviewer（S7.regression 差分模式）核心定义同等效力，冲突时本文件优先。router 派发时完整内联本文件，行首标注 `[profile hw-test 增量]`。

## S7.regression 差分模式检查维度增量

- **覆盖对齐具体化**：verify-layer:dut 的 AC 用例核对**移交 S7.dut witness**（见 agents/dut-verify-witness.md）——本门禁只确认其在 dut-testcases.yaml 有登记，不重复逐条核对
- **mock 掩蔽具体化**：mock 掉的串口/DUT 交互依赖是否恰好藏住了被测风险（对照 S6 各分支场景化 DUT 验证已暴露的掩蔽模式）
