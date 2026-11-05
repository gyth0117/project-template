---
title: copperhead（copperheadhq/copperhead）调研报告
doc_type: research
subject: copperheadhq/copperhead
snapshot_date: 2026-10-16
archived_date: 2026-10-17
sources: [github-rest-api, npm-registry, local-clone-and-run]
tags: [copperhead, kicad, eda, ai-agent, tool-evaluation, verification, license, mcp]
---

> 快照式调研：正文里的星数、推送日期、版本号等均为 `snapshot_date` 当天取值，会随后变化；逐条证据与出处见正文，除文内标注的实测项外未二次复核。

# copperhead（copperheadhq/copperhead）调研报告

- 调研日期：2026-10-16（Asia/Shanghai）
- 调研对象：https://github.com/copperheadhq/copperhead
- 数据来源：GitHub REST API、npm registry、浅克隆 main@59f49ffe（v0.12.0）源码、本机实测
- 源码核对：在本机的一次性临时克隆（main@59f49ffe，v0.12.0）上进行；该克隆是机器本地临时目录，不属于本库，也不随本库分发

---

## 0. 结论先行

`[事实]` 这是一个面向 KiCad 的 AI agent CLI：用自然语言对 `.kicad_sch` / `.kicad_pcb` 做改动，改完自己跑 `kicad-cli` 做 ERC/DRC，不过就回滚。

`[事实]` 它的核心卖点不是"让 AI 画板"，而是**两条结构性不变量**：没有通过校验的变更提案就不能编辑原理图；没有 ERC/DRC 通过就不能算完成。这两条是代码级实现的，不只是提示词约束。

`[推断]` 真正值钱的是"设计文档 ↔ 原理图"的漂移检查与确定性绘图引擎（LLM 之外的部分）。这部分已经可离线验证、可进 CI；而"模型驱动的改板循环"是它的宣传重心，却也是**作者自己承认尚未端到端跑通**的部分。

`[推断]` 对你的模板库而言：`TEMPLATES.md` 明确标注"PCB 布局布线、Gerber、贴片、生产文件 = 无模板"，copperhead 正好落在那个缺口上；但它不是脚手架模板，而是一个需要本地 KiCad + 模型预算的工具，落库方式与 #1~#4 都不同。

---

## 1. 基本情况

| 项目 | 值 | 来源 |
|---|---|---|
| 仓库 | `copperheadhq/copperhead`（Apache-2.0） | GitHub API |
| 定位一句话 | "Cursor for circuit boards" / "Hardware as fast as software" | README |
| 创建 / 最近推送 | 2026-07-18 / 2026-10-16（调研当天仍在提交） | GitHub API |
| 当前版本 | 0.12.0（`package.json`），npm 上 11 个版本，首个 2026-07-18 | package.json / npm registry |
| 语言 / 体积 | TypeScript，src 83 个文件 27,744 行；test 81 个文件 21,104 行 | 本地统计 |
| 社区 | 581 stars / 121 forks / 222 open issues / 18 位贡献者 | GitHub API |
| 贡献集中度 | 首位贡献者 324 次提交，其余 17 人合计约 100 次 | GitHub API contributors |
| npm 维护者 | 1 人（animeshchouhan） | npm registry |
| 依赖面 | Node ≥ 20、KiCad ≥ 8 且 `kicad-cli` 在 PATH、一个模型后端 | README |

`[事实]` 仓库由 `chouhanindustries/copperhead` 改名/迁移到 `copperheadhq/copperhead`：历史 release 正文里的链接仍指向旧组织，API 返回新组织。

---

## 2. 它到底做什么

### 2.1 两种工作模式

- `copperhead create --brief brief.md`：从产品简报跑完整流水线（spec → 架构 → 选型 → 原理图 → 初稿布局 → Gerber/固件脚手架/开发计划）。
- `copperhead do "<改动>"` / 默认 `repl`：在已有 KiCad 仓库上做一处改动，像 coding agent 改代码那样改板子。

### 2.2 两条不变量怎么落地的（代码级）

`[事实]` 编辑类工具默认不在模型可见的工具列表里，只有 OpenSpec 变更提案通过校验后才解锁：

- `src/agent/context.ts:20` 定义 `editsUnlocked` 标志；
- `src/agent/loop.ts:281` 初始化为 `false`，`src/agent/loop.ts:510` 注释说明"提案验证前不向模型广告编辑工具"；
- `src/capabilities/index.ts:44` 用 `requiresUnlock` 给能力加门禁；`src/capabilities/handlers.ts:240` 是唯一解锁点；
- `src/agent/tools.ts:30-32` 对未解锁的调用返回 `unavailable` 信封，而不是报错崩溃。

`[事实]` 提交前必须过 ERC/DRC，且每次改动在 git 快照里执行，验证不过就回滚 —— 这是 README 与 `SPEC.md` 的 AC-3.6 要求，`test/safety.test.ts` 覆盖该路径。

### 2.3 文档即记忆（漂移检查）

`[事实]` `copperhead init` 在目标仓库生成 `docs/SPEC.md`、`BOM.md`、`PINOUT.md`、`SUBSYSTEMS.md`、`LAYOUT.md`，加 `.copperhead/config.json` 与 `runs/` 审计轨迹（`openspec/specs/SPEC.md` §2.2）。

`[事实]` `copperhead check` 会比对 `BOM.md` 与原理图是否一致（doc drift），不一致即失败；`do` 改一处值会同步传播到所有引用它的文档。

`[事实]` 这里有个真实脆弱点（README 自己写明）：漂移检查按**列位置**读取 `BOM.md` 的前三列，重排列会读到错单元格并报出假的漂移错误。

### 2.4 确定性绘图引擎（LLM 之外的部分）

`[事实]` `src/kicad/draft/engine.ts` 6,512 行，负责从网表意图计算放置、走线、电源符号、分组框；配套一个只读可读性检查器（legibility）和评分器（score）。`draft schematic` / `score schematic` 不调用模型、不联网。

`[事实]` `manual-tests/reference-boards/` 存了 4 个"钉住"的参考板，CI 里逐字节比对引擎重绘结果；`manual-tests/real-designs/` 用 9 个真实开源设计（CM5、RP2040、Xilinx 等）做人工目视 + 机器网表比对。

### 2.5 模型后端

`[事实]` 支持：`OPENAI_API_KEY` / `ANTHROPIC_API_KEY`，保存登录态的 `--model codex`（Codex CLI）、`--model claude-code`（Claude Agent SDK）、`--model cursor`（Cursor Agent CLI），以及任意 OpenAI 兼容端点 `compat:<id>`。

`[事实]` 用保存登录态时可零 API key 运行；README 明确披露 Codex 后端的边界：Codex 会话日志在 `~/.codex/sessions/` 下，**不在 copperhead 的脱敏边界内**。

### 2.6 两个文档没重点写的能力

`[事实]` `copperhead review` 存在且标注 EXPERIMENTAL：确定性 sweep + 按领域（电源/MCU/存储/固件/物理/布线/制造/BOM）的模型 pass + 独立 verifier 决定结论，产物落盘可 `--replay` 逐字节复现，且**不写设计目录**（`src/review/run.ts:1-12`）。README 的 CLI 章节没列这条，只有 `--help` 里有。

`[事实]` `copperhead mcp` 通过 stdio 暴露恰好 5 个粗粒度工具（check/init/do/sync/doctor），刻意不给文件编辑工具，防止宿主 agent 绕过门禁（`integrations/README.md`）。

---

## 3. 我做的独立验证

### 3.1 方法

在 Windows 本机、KiCad 10.0.4（`kicad-cli` 已装）、Node 24 环境下：浅克隆源码 → 安装依赖（pnpm）→ 跑类型检查与测试。测试需要 KiCad 全局 footprint 库表，按仓库 CI 的做法播种一份到临时 `KICAD_CONFIG_HOME`；因本机 git 默认 `core.autocrlf=true` 而仓库没有 `.gitattributes`，额外做了两轮对照。

### 3.2 结果

| 验证项 | 结果 | 判定 |
|---|---|---|
| 5 个核心测试文件（sexp / init-check / bom-export / tool-registry / draft-tools） | 90 用例，89 通过 | `[事实]` 通过 |
| 其中唯一失败 AC-2.1「干净 fixture 全绿」 | 首次失败：ERC 报 2 个违规 | `[事实]` 环境问题：播种 KiCad 全局库表后 `ok=true, erc=0, drc=0, drift=ok, legibility=0 error` |
| 完整离线套件（CRLF 工作区） | 1140 通过 / 39 失败 / 21 跳过，16 个文件失败 | `[事实]` |
| 完整离线套件（LF 工作区 + 关闭 autocrlf） | 1145 通过 / 34 失败 / 21 跳过，13 个文件失败 | `[事实]` |
| 类型检查 | 未完成：`pnpm exec` 触发依赖重装且沙箱内无网络，中断 | `[事实]` 此项未验证 |

### 3.3 对那 34 个失败的分类

`[事实]` 失败清单集中在：`kicad-cli-resolve`(8)、`cli-draft`(5)、`draft-reference-boards`(4)、`entry-point-parity`(3)、`cli-surface`(3)、`mcp-stdio`(2)、`preflight`(2)、`repl`(2)、`review`(2)、`safety`(1)、`draft-engine`(1)、`draft-tools`(1)、`board-populate`(1)。

`[事实]` 仓库 CI 只在 `ubuntu-latest` 上跑，没有 Windows/macOS job（`.github/workflows/ci.yml`），却在 README 中宣称支持 Windows 自动发现 KiCad 安装目录。

`[推断]` 多数失败有明确的平台解释：`safety` 用 `chmod(0o000)` 造"不可读文件"（NTFS 下无效）；`review` 用符号链接越界检查（Windows 需要特权）；`mcp-stdio` 依赖 `npx`（本机 node 运行时没有 npm/npx）；`kicad-cli-resolve` 与 `preflight` 依赖 POSIX 路径/`ENOTDIR` 语义；`cli-*`、`entry-point-parity`、`repl` 涉及路径与字节级比对。

`[推断]` 两类不能用"平台差异"一句话带过：`draft-reference-boards` 的 4 个"逐字节复现"用例和 `entry-point-parity` 的 3 个"入口与 CLI JSON 逐字节一致"用例，属于算法输出与契约层面，需要 Linux 复跑才能排除"Windows 上引擎输出确实不同"。

`[诚实声明]` 我没有 Linux 环境，因此**不能**断言这些用例在 CI 上是绿的；只能判断它们与平台强相关。因此本报告不把"离线套件全绿"当作已证实事实。

---

## 4. 成熟度判断

`[事实]` 作者在 README「Maturity」与 `ROADMAP.md` 里的自评是：

- **Solid**：`init`、`check`/`verify` 确定性、不调用模型、CI 里对真实 KiCad fixture 跑绿（脚手架、ERC/DRC、s-expression 读写、漂移检测、fab 导出）。
- **Implemented, not yet proven**：agent 循环（`do`、`sync --resolve`、`create`）结构与门禁完整，但**需要真实模型的验收测试尚未被观察到端到端通过**。
- **Always**：所有变更在 git 快照内执行，验证失败回滚；"最坏情况是一次空提交，而不是被弄坏的原理图"。

`[事实]` 与之吻合的代码事实：`test/agent-integration.test.ts:79` 与 `:199` 用 `describe.skipIf(!key)` 把 AC-3.x 全部跳过 —— 没有 key 的 CI 永远不会跑这条主线。

`[事实]` 仓库里只有 3 个真实流水线日志（`pipeline-run-logs/`），文件名分别是 `spec-seed-contract-stall`、`run-through-part-selection`、`schematic-bootstrap-hang`，环境是 Linux + claude-code + v0.5.0 —— 记录的是当时卡住/挂起的现场，不是通过的验收记录。

`[推断]` 所以当前的准确表述是：**"确定性部分已被工程化并自我验证，模型驱动部分有完整门禁设计但没有公开的通过证据。"** 这条差距恰好是它的 ROADMAP Phase 1，作者自己排在最前面，优先级判断是清醒的。

---

## 5. 风险与最强反对意见

`[事实]` 支持投入的理由：门禁是结构实现而非提示词、确定性部分可离线验证、Apache-2.0 全开源、产出是纯 markdown/JSON 无锁定、有 `review` 与 MCP 两个可独立使用的入口。

`[推断]` 反对意见（按杀伤力排序）：

1. **核心价值未经证明**。买点"AI 改板并通过 ERC/DRC"从未被公开验证过；能验证的部分（init/check/draft/export）本身并不需要 LLM，价值密度低得多。
2. **单点依赖**。1 位作者承担约 76% 提交，npm 也只有 1 位维护者；222 个 open issue 对 581 stars 的比例偏高，是早期噪声阶段的典型形态。
3. **平台现实与宣称不符**。宣称支持 Windows，但没有任何跨平台 CI；本机实测其离线套件在 Windows 上有 34 个失败。真要在 Windows 上长期用，修测试的成本要自己承担。
4. **它不解决布线**。明确不是自动布线器，"draft layout"只是初稿；DRC 干净 ≠ 可制造，最终仍要人在 KiCad 里做布局布线。
5. **成本不透明**。`do`/`create` 要反复读写大体积 s-expression 文本，token 消耗取决于拓扑；作者为此加了响应缓存/断点续跑才让长任务可承受。
6. **脆弱契约**。`BOM.md` 必须保持前三列顺序否则漂移检查误报，这类"位置敏感"约定对多人和多 agent 协作不友好。
7. **大文件**。6512 行的 `engine.ts`（含 372 KB 源码）与 70 KB 的 `create.ts`，是典型的"一个功能一个巨文件"形态，二次开发心智负担高。

`[事实]` 需要点名的前提：以上判断都建立在"仓库 + 我本机复现"的证据上；我没有做真实改板任务（需要模型额度与真实板子）。

---

## 6. 与你现有工作台的关系

`[事实]` 你的 `TEMPLATES.md` §2 明确写着"PCB 布局布线、Gerber、贴片、生产文件 → 无模板；现模板只到原理图/网表"。copperhead 恰好在原理图之后、布局布线之前占位：它做 ERC/DRC、BOM 导出（JLCPCB/Digikey/Mouser 格式）、漂移检查，并宣称给出布局初稿。

`[事实]` copperhead 的 ROADMAP 把 **kicad-happy 的 release gate 明确列为参考实现**（Phase 2 item 1 原文："kicad-happy's release gate is the reference"）。你本地已装 kicad-happy 插件 —— 两者不是竞争关系：kicad-happy 偏分析/审查，copperhead 偏"改动 + 门禁 + 回滚"。

`[事实]` Codex 集成是明确缺口：`integrations/README.md` 里 "Codex" 一节直说 Codex 读 `AGENTS.md`、没有 skill 格式的等价物，只能把指导粘贴进项目 `AGENTS.md`；MCP 工具面本身与宿主无关。

`[推断]` 若要落成模板库里的第 5 个模板，形态上更接近"安装式 + 需外部依赖"（要 npm 全局包、KiCad、模型后端），而不是 #1 那种拷走就能跑的脚手架；且需要先决定是"推荐工具"还是"内置工作流"。

---

## 7. 建议

`[建议]` 短期（零成本）：

1. 只用确定性部分：`init` + `check` + `export bom`（LLM-free、可进 CI），先用在一两块已有 KiCad 项目上，验证漂移检查是否对你有用。
2. 想评核心价值而非工具价值，就先看它 Phase 1 是否落地（live 验收跑通 + 公开 `create` 记录）。这是唯一能把它从"设计得不错"变成"确实能用"的证据。

`[建议]` 若要试模型循环：用 `--model codex`（复用你已登录的 Codex，不额外买 key），在**分支**上跑 `copperhead do`，先做无风险改动（改网络名、加测试点），并准备好"回滚 = 空提交"的心理模型。

`[反对意见]` 如果你的真实需求是 PCB 布局阶段的生产文件与 DFM，copperhead 现在给不了：它明确不做布线、不做 DFM 签核，也不承担工程责任。此时继续用 kicad-happy 的检查 + 人工布局，比引入一个早期项目更划算。

---

## 8. 本次未核查（诚实边界）

- 类型检查未跑通（工具链中断）。
- 未在 Linux 上复现套件，无法确认 CI 绿灯；因此 34 个失败中"真实缺陷 vs 平台差异"未完全分离。
- 未使用真实模型跑 `do` / `create` / `review`，未验证 token 成本、成功率、实际出图质量。
- 未审计安全性（提示词注入面、`compat:` 端点的数据外流路径、`mcp` 无鉴权场景）。
- 未核对 open issue 中的具体缺陷分布（222 条未逐条读）。
