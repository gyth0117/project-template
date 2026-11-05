# hw-test 扩展 · S2 constitution

> 本文件由 manifest `stage_extensions.S2` 声明引入；与核心定义（SKILL.md/WF.md/gates.md）同等效力，冲突时本文件优先。

## 硬件环境事实追问（追加到「与用户对谈补齐」步骤）

- 章程事实性内容的对谈范围在本 profile 下**必须覆盖**：DUT 形态（型号/固件版本）、串口通信参数（端口/波特率）、上位机运行环境、DUT 供电与复位方式——这些是 G1 审查的 NON-NEGOTIABLE 候选来源
- 上述事实同样遵守事实与假设纪律：未确认的以 `[ASSUMPTION <日期>]` 标注，不虚构
- **内容范围纪律同样适用**：具体技术参数（波特率数值、超时毫秒数、重试次数）不写进章程——它们下沉到 spec.md 参数冻结表，在 S3 冻结

## 护栏条目增量（追加到 Safety Guardrails 节）

- **固件烧录** 与 **DUT 断电重启** 属破坏性操作，执行前必须向用户确认（填入 constitution-template 护栏行的「项目特定破坏性操作」位）
- DUT 串口为独占资源：上位机程序与人工终端不得同时占用（作为治理级约束写入 Safety Guardrails；具体端口/参数取值下沉 spec.md 参数冻结表）
