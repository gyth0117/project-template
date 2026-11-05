# LTspice Circuit Generation Template

面向功能 Prototype 的电路生成、LTspice 可视化、SpiceLib 调参和需求报告模板。

## 边界

- 只做电路仿真、波形、参数优化和报告。
- 不做 PCB、Gerber、BOM、采购或生产制造。
- LTspice 是唯一默认仿真器。
- 目标是功能可复现，不默认做可靠性、温度 corner、老化和 EMC。
- 用户负责产品功能、用途、优先级、报告要求和分发模型；技术方案由
  Codex 调研后决定。

## 环境

- Windows
- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- LTspice 26.x
- Codex + 已接入的 LTspice MCP

## 部署

只复制模板，不直接修改模板库本体：

```powershell
Copy-Item -Recurse `
  D:\01_lixuan\01_AI\00_Project_Template\ltspice-circuit-generation-template `
  D:\projects\my_circuit

cd D:\projects\my_circuit
uv sync --extra dev
uv run circuitgen check
```

## 快速验证

```powershell
uv run circuitgen generate `
  --topology examples\rc_lowpass\topology.json `
  --params examples\rc_lowpass\params.json `
  --out examples\rc_lowpass\design.asc `
  --params-inc examples\rc_lowpass\params.inc

uv run circuitgen run `
  --topology examples\rc_lowpass\topology.json `
  --params examples\rc_lowpass\params.json `
  --requirements examples\rc_lowpass\report-requirements.json `
  --run-dir examples\rc_lowpass\runs\demo
```

报告位于 `run-dir/report/report.html`。每条用户要求的电气参数都必须有
当前 RAW 生成的波形，不允许只给数值。

## 核心流程

1. 用户提交产品简报。
2. Codex 做系统级调研，查已有实现、典型拓扑、参考设计和器件路线。
3. 用 brainstorming 和 grill-with-docs 只澄清产品级未决问题。
4. 根据“用户需求 + 调研结果”形成 spec。
5. 用户判断单一功能还是多个独立功能；agent 决定内部 block/subcircuit。
6. 每个 feature 单独调研后，才生成自己的 spec 和 `topology.json`。
7. 优先复用 LTspice 参考 `.asc`；没有参考时使用坐标生成器。
8. Codex MCP 生成网表并与 `topology.json` 对比。
9. 不一致时做视觉检查，最多自动修复三次；之后人工介入。
10. SpiceLib 运行确定性仿真和参数优化。
11. 按 `report-requirements.json` 生成波形和结果报告。
12. 将可复用经验写入 `lessons/`。

完整规则见 `AGENTS.md` 和 `docs/workflow/README.md`。

## 器件与本地库

v1 从 LCSC/嘉立创器件库选择候选，查询结果以快照形式写入 feature 的
`parts.json`。仿真运行不需要在线 API。

本地库只保留 `library/pspice-inbox/`。以后用户只需把 PSpice 模型放进
该目录，模板再自动生成索引、引脚映射和兼容性结果。

## 测试

```powershell
uv run pytest -q -m "not integration"

$env:CIRCUITGEN_RUN_LTSPICE="1"
uv run pytest -q
```

LTspice 在受限沙箱中可能无法访问用户库目录；Windows 真实集成测试应在
普通用户环境中运行。

## 已知限制

- 当前坐标生成器覆盖简单的 series/shunt 两端 R/C/L 拓扑。
- 复杂拓扑应先用已验证 `.asc` 作为参考，或继续扩展坐标生成器。
- 本地 PSpice 模型扫描和兼容性验证仍是占位，v1 尚未实现。
- MCP 是 Codex 交互入口，不是 Python 仿真 API；Python 批量运行使用 SpiceLib。
- 没有用户明确要求时，不输出可靠性分析。

## 许可证

模板采用 GPL-3.0-only。SpiceLib 为 GPL-3.0，LTspice 和厂商模型另有各自
许可。对外分发前阅读 `THIRD_PARTY_NOTICES.md` 和 ADR 0002。

