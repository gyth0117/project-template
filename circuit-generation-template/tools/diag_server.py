"""拦截 SpiceServer，打印 PySPICE 传给 ngspice 的完整 input + ngspice 原始输出。

当 PySPICE 子进程模式报 "Cannot locate binary data" 等错误时运行，
定位是 PySPICE 发的 netlist 有问题还是 ngspice 输出解析有问题。

运行：uv run python tools/diag_server.py
"""
import os
import sys
import subprocess

if os.name == "nt":
    os.environ["PATH"] += r";C:\Spice64\bin"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySpice.Spice.NgSpice.Server import SpiceServer

_orig = SpiceServer.__call__


def patched(self, spice_input):
    print("=== PySPICE 传给 ngspice 的完整 input ===")
    print(spice_input)
    print("=== END input ===\n")
    r = subprocess.run((self._spice_command, "-s"),
                       input=str(spice_input).encode("utf-8"),
                       capture_output=True)
    print("returncode:", r.returncode)
    print("=== stdout repr 前 1200 字节 ===")
    print(repr(r.stdout[:1200]))
    print("\n=== stderr ===")
    print(r.stderr.decode("utf-8", "replace")[:1200])
    raise SystemExit("诊断结束")


SpiceServer.__call__ = patched

# 用范例电路测试
try:
    from circuits.example_amp import build_example_amp
    c = build_example_amp()
except ImportError:
    print("✗ 未找到 example_amp，无法测试")
    sys.exit(1)

sim = c.simulator(simulator="ngspice-subprocess",
                  spice_command=r"C:\Spice64\bin\ngspice_con.exe")
try:
    sim.operating_point()
except SystemExit:
    pass
