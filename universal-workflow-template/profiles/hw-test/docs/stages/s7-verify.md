# hw-test 扩展 · S7 verify

> 本文件由 manifest `stage_extensions.S7` + `state_machine.stages.S7` 声明引入；与核心定义（SKILL.md/WF.md/gates.md）同等效力，冲突时本文件优先。
> 本 profile 下 S7.sequence = `[regression, report, dut]`（manifest 经 sequence_append 追加 dut），产物追加 `specs/<feature>/dut-evidence/`。

## 第三步 HW DUT 整机试跑（G-SIGN：AI 见证 + Human 实机操作验收共签）

全部模块合入主线后的**整机真机验收**——对应"全部模块开发完，连接硬件试跑一次，最后验收通过"。S6 各分支已做过场景化验证，本步为**整机全集复跑 + Human 亲手操作**。

1. **准备**：DUT 连接探测——运行 `.fusion/profiles/hw-test/scripts/dut/dut_probe.py`（连接、波特率、固件版本核对；版本不匹配 fail-fast，禁止带错版本上机）
2. **执行**：`.fusion/profiles/hw-test/scripts/dut/dut_test_runner.py` 按 DUT 测试清单跑全部 verify-layer:dut 的 AC（**整机 TC 全集复跑**，含 S6 各分支已过的场景化用例），证据按用例归档到 `specs/<feature>/dut-evidence/<case-id>/`（命令、响应、时间戳、原始串口日志、JSON 摘要）。常驻串口监控全程捕获，避免事后拼凑
3. **AI 见证**：派发 `.fusion/profiles/hw-test/agents/dut-verify-witness.md`（全新上下文）逐条核对证据包：断言全 PASS / 无未解释的 error、panic、复位 / 时间戳连续 / 与 AC 判定信号一致 → AI 签名附证据索引
4. **Human 实机操作验收共签**：AI 按 TEST-REPORT §7「Human 实机操作 Checklist」逐项引导 Human **亲手操作真机**（上电、按键、观察状态灯/串口输出等），逐项确认后，AskUserQuestion 呈递 DUT 证据摘要 + AI 见证结论 + checklist 逐项结果 → Human 复核 → 双签完成（manifest G7.dut `human_mode: 实机操作验收`；Human 签名前置条件 = 实机操作验收完成，见 gates.md §G-SIGN）

实现细节（协议参数、超时重试、日志格式）见 [../references/dut-driver.md](../references/dut-driver.md)。

## report 步增量（第二步 TEST-REPORT）

- 第 5 节「建议 Human 重点关注项」追加 **DUT 差异关注点**：mock/unit 与真机可能的行为差异（时序、上电状态、串口噪声）——供 Human 在签发报告时预判 S7.dut 风险
- 第 7 节「Human 实机操作 Checklist」槽位由本 profile 填充：列出需 Human 亲手操作的验收项（上电初始化观察、关键功能手动触发、异常恢复操作等），逐项含操作步骤与预期现象

## 失败路径（dut 步适用，同核心规则）

- S7.dut 失败 → bug 流水线（bug.assess → bug.fix → bug.test）→ 重入 S7.regression
- 缺陷若涉及冻结模块接口 → 回 S6 重开该模块 mini-cycle（gates.md §G6）

## 完成标志增量

- 核心两步（regression / report）通过之外，**dut 步双签有效**：dut-evidence/sign-off.yaml 满足 G-SIGN 校验（`ai.verdict == recommend-approve` 且 `human.verdict ∈ {approved, approved-with-comments}`），且 §7 实机操作 checklist 逐项已确认
