# LTspice Prototype Template Instructions

## 角色

用户是产品经理和项目经理。只询问产品功能、用途、优先级、报告要求和
分发模型。拓扑、内部子电路、器件、参数、分析设置和坐标由 agent 决策。

## 硬性流程

1. 先做系统级调研，再进入 brainstorming / grill-with-docs。不能在调研前
   让用户指定详细技术指标。
2. `spec.md` 必须由“用户需求 + 调研结果 + agent 技术决策”共同形成。
3. 用户只判断一个功能还是多个独立功能。单功能内部仍可由 agent 拆
   block/subcircuit。
4. 每个 feature 必须先写自己的 `research.md`，再写 `spec.md` 和
   `topology.json`。
5. 模板是功能 Prototype。没有明确需求时，不增加温度 corner、老化、
   EMC、降额或量产可靠性分析。
6. `topology.json` 是唯一电气契约。`.asc` 是实现，`.net` 是构建产物。
7. 优先复用已验证 `.asc`。没有参考时使用坐标生成器，不能默认转人工。
8. Codex MCP 负责打开 `.asc`、生成网表、运行、读取 log/RAW 和查看 GUI。
   Python 通过落盘产物校验，不在普通 Python 中直接调用 MCP。
9. 网表不一致时，用截图和 diff 定位。自动修改最多三次；第三次失败后
   生成 HANDOFF，禁止第四次自动修改。
10. 优化用 SpiceLib。任何需求失败都应作为约束惩罚，不能只优化一个指标
    而忽略其它需求。
11. 报告只输出 `report-requirements.json` 中的要求。每条电气要求必须包含
    当前 RAW 生成的波形、数值、阈值和 pass/fail。
12. 器件优先从 LCSC/嘉立创库选择。v1 只保留 `library/pspice-inbox/`，
    不要求用户维护本地库结构。
13. 分发模型未变化时按 GPL-3.0 内部/开源使用。不要把 SpiceLib wheel、
    LTspice 或未授权厂商模型复制进模板。

## 常用命令

```powershell
uv run circuitgen check
uv run circuitgen generate --topology <topology.json> --params <params.json> --out <design.asc>
uv run circuitgen run --topology <topology.json> --params <params.json> --requirements <report-requirements.json> --run-dir <run-dir>
uv run circuitgen optimize --topology <topology.json> --params <params.json> --requirements <report-requirements.json> --config <optimization.json> --run-dir <run-dir>
uv run circuitgen budget record --ledger <repair-ledger.jsonl> --budget-key <key> --attempt <0-3> --revision <rev> --after-hash <sha256> --trigger <reason> --hypothesis <text>
uv run circuitgen budget verify --ledger <repair-ledger.jsonl>
pwsh tools\capture_ltspice.ps1 -ProcessId <pid> -Document <design.asc> -DisplayedSha256 <mcp-content-hash> -Output <screenshots\fit.png> -ZoomMode fit
uv run pytest -q -m "not integration"
```

修改 `.asc` 前，Codex 必须先读取 LTspice MCP 的
`SCHEMATIC-REFERENCE.md`。`.asc` 使用 Windows-1252；新增内容只用 ASCII，
micro 写 `u`，不要写 `µ`。

