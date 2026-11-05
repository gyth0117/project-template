"""dut_console.py — DUT 串口控制台库（hw-test profile S7.dut 驱动层）

被 dut_probe.py / dut_test_runner.py 共用。设计规范见
.fusion/profiles/hw-test/docs/references/dut-driver.md。

依赖: pyserial  (缺失时报错并给出安装指引)
  pip install pyserial
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import serial  # type: ignore
    from serial.tools import list_ports  # type: ignore
except ImportError:
    sys.stderr.write(
        "[dut-console] 缺少 pyserial。安装: pip install pyserial\n"
    )
    raise


@dataclass
class StepResult:
    send: str
    expect: str = ""
    expect_regex: str = ""
    got: str = ""
    ms: int = 0
    pass_: bool = False


@dataclass
class ConsoleConfig:
    port: str = "auto"
    baudrate: int = 115200
    timeout_s: float = 3.0
    retries: int = 1
    error_patterns: list[str] = field(
        default_factory=lambda: ["ERROR", "panic", "HardFault", "WDT reset"]
    )


class DutConsole:
    """串口命令收发 + 原始日志落盘 + 错误模式监控。"""

    def __init__(self, cfg: ConsoleConfig, log_dir: Path):
        self.cfg = cfg
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._log_path = log_dir / "session.log"
        self._log = self._log_path.open("a", encoding="utf-8")
        self.ser: serial.Serial | None = None
        self.monitor_hits: list[dict] = []

    # ---------- 连接 ----------

    def resolve_port(self) -> str:
        if self.cfg.port != "auto":
            return self.cfg.port
        ports = [p.device for p in list_ports.comports()]
        if not ports:
            raise RuntimeError("未发现任何串口设备")
        if len(ports) > 1:
            raise RuntimeError(
                f"多个串口 {ports}，请在 dut-config.yaml 显式指定 port"
            )
        return ports[0]

    def open(self) -> None:
        port = self.resolve_port()
        self.ser = serial.Serial(
            port=port, baudrate=self.cfg.baudrate, timeout=self.cfg.timeout_s
        )
        self._log_line(f"=== OPEN {port} @ {self.cfg.baudrate} ===")

    def close(self) -> None:
        if self.ser and self.ser.is_open:
            self.ser.close()
        self._log_line("=== CLOSE ===")
        self._log.close()

    # ---------- 收发 ----------

    def send_expect(
        self,
        cmd: str,
        expect: str = "",
        expect_regex: str = "",
        timeout_s: float | None = None,
        retries: int | None = None,
    ) -> StepResult:
        """发送命令并等待期望输出。超时按失败处理，默认只重试 cfg.retries 次。"""
        import re

        timeout = timeout_s or self.cfg.timeout_s
        retries = self.cfg.retries if retries is None else retries
        res = StepResult(send=cmd, expect=expect, expect_regex=expect_regex)

        deadline_all = time.monotonic() + timeout * (retries + 1)
        while time.monotonic() < deadline_all:
            t0 = time.monotonic()
            self._write(cmd)
            buf = self._read_until(timeout)
            res.got = buf
            res.ms = int((time.monotonic() - t0) * 1000)
            ok = True
            if expect and expect not in buf:
                ok = False
            if expect_regex and not re.search(expect_regex, buf):
                ok = False
            if not (expect or expect_regex):
                ok = bool(buf.strip())  # 无期望时至少要有回显
            if ok:
                res.pass_ = True
                return res
            self._check_error_patterns(buf, cmd)
            time.sleep(0.05)
        return res  # pass_=False

    # ---------- 内部 ----------

    def _write(self, cmd: str) -> None:
        assert self.ser is not None, "串口未打开"
        self._log_line(f">>> {cmd}")
        self.ser.write((cmd + "\r\n").encode("utf-8"))

    def _read_until(self, timeout: float) -> str:
        assert self.ser is not None
        buf = b""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            chunk = self.ser.read(256)
            if chunk:
                buf += chunk
                text = chunk.decode("utf-8", errors="replace")
                for line in text.splitlines():
                    self._log_line(f"<<< {line}")
                self._check_error_patterns(text, "(monitor)")
        return buf.decode("utf-8", errors="replace")

    def _check_error_patterns(self, text: str, context: str) -> None:
        ts = time.strftime("%Y-%m-%dT%H:%M:%S")
        for pat in self.cfg.error_patterns:
            if pat and pat in text:
                self.monitor_hits.append(
                    {"pattern": pat, "context": context, "ts": ts}
                )
                self._log_line(f"!!! MONITOR HIT [{pat}] context={context}")

    def _log_line(self, line: str) -> None:
        ts = time.strftime("%Y-%m-%dT%H:%M:%S")
        self._log.write(f"[{ts}] {line}\n")
        self._log.flush()
