"""诊断 ngspice 子进程：打印版本 + 手动跑 netlist 看原始输出。

仿真报错时运行，定位是 ngspice 本身的问题还是解析问题。
新工程无需修改（会自动用项目里的范例电路做最小测试）。

运行：uv run python tools/diag_ngspice.py
"""
import os
import subprocess
import sys

# 确保 ngspice 在 PATH
if os.name == "nt":
    os.environ["PATH"] += r";C:\Spice64\bin"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

print("=== ngspice 版本 ===")
ngspice_exe = "ngspice_con" if os.name != "nt" else r"C:\Spice64\bin\ngspice_con.exe"
r0 = subprocess.run([ngspice_exe, "-v"], capture_output=True, text=True)
print("returncode:", r0.returncode)
print("STDOUT:", (r0.stdout or "")[:500])
print("STDERR:", (r0.stderr or "")[:500])

# 用范例电路做最小测试
print("\n=== 构建 netlist 并手动跑 ===")
try:
    from circuits.example_amp import build_example_amp
    c = build_example_amp()
    full = str(c) + "\n.OP\n.AC dec 10 1 1Meg\n.END\n"
except ImportError:
    # 没有范例电路就用最简 netlist
    full = """* minimal test
V1 in 0 DC 5
R1 in out 1k
R2 out 0 1k
.OP
.AC dec 10 1 1Meg
.END
"""
    print("  （未找到 example_amp，用最简 RC 分压 netlist）")

with open("diag.cir", "w", encoding="ascii") as f:
    f.write(full)
print(full)

print("=== ngspice_con -b diag.cir ===")
r = subprocess.run([ngspice_exe, "-b", "diag.cir"],
                   capture_output=True, text=True)
print("returncode:", r.returncode)
print("--- STDOUT (前 1500 字符) ---")
print((r.stdout or "")[:1500])
print("--- STDERR (前 1500 字符) ---")
print((r.stderr or "")[:1500])
