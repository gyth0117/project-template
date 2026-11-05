# DUT 驱动层设计（串口/脚本驱动）

> hw-test profile S7.dut（第三步）的实现规范。借 gstack ios-qa 的常驻守护进程模式，改造为通用串口 DUT 驱动。
> 脚本安装后位于 `.fusion/profiles/hw-test/scripts/dut/`（下文脚本名均相对该目录）。

## 脚本职责

| 脚本 | 职责 | 关键行为 |
|------|------|---------|
| `dut_probe.py` | 连接探测 | 枚举/尝试串口 → 握手 → 读取固件版本 → 与 `dut-config.yaml` 期望版本比对，不匹配 **exit 2 fail-fast** |
| `dut_console.py` | 串口控制台库 | 命令收发、超时/重试、原始日志落盘；被 runner 与监控循环共用 |
| `dut_test_runner.py` | 测试执行 | 读测试清单 YAML → 逐用例执行 → 按用例归档证据 → 汇总 JSON 摘要 + exit code |

## 配置：`specs/<feature>/dut-config.yaml`

```yaml
port: COM3            # 或 auto: 自动探测
baudrate: 115200
firmware_version: "1.2.3"     # probe 核对用；不匹配 fail-fast
handshake: { send: "AT+PING", expect: "PONG", timeout_s: 3 }
monitor: { error_patterns: ["ERROR", "panic", "HardFault", "WDT reset"], duration_s: null }  # null=随测试全程
```

## 测试清单：`specs/<feature>/dut-testcases.yaml`

```yaml
- case: DUT-001
  ac: AC-7                # 对应 spec.md 的验收标准 ID
  steps:
    - { send: "CMD1", expect: "OK", timeout_s: 2 }
    - { send: "STATUS?", expect_regex: "STATE=(IDLE|RUN)", timeout_s: 2 }
  assert_all_pass: true
```

## 证据包结构

```
dut-evidence/<case-id>/
├── session.log          # 原始串口日志（时间戳逐行）
├── result.json          # { case, ac, steps: [{send, expect, got, pass, ms}], verdict, timestamps }
```

汇总：`dut-evidence/summary.json`——dut-verify-witness 与 Human 共签的核对基准。

## 硬性规则

1. **fail-fast**：probe 失败（含固件版本不匹配）绝不进入测试执行
2. **全程监控**：监控循环从 probe 成功起持续捕获 error_patterns，命中即记入该时刻所属用例的证据
3. **证据不可变**：归档后的 evidence 目录只追加不修改；重跑写入新时间戳目录
4. **超时即失败**：无响应按 timeout 处理记 FAIL，不自动重试超过 1 次（重试需在用例中显式声明）
5. **pyserial 依赖**：运行前检查，缺失时明确报错并给出安装指引
