"""SKiDL + KiCad 联动测试：symbol 库加载、器件实例化、网表/原理图导出。

新工程无需修改，直接运行验证 KiCad 联动是否正常：
    uv run python tools/test_skidl_kicad.py

⚠ generate_schematic 必须传 top_name，否则文件名 = 脚本名（踩坑）
"""
import os
import sys

_PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _PROJ_ROOT)

# ⚠ 必须在 import skidl 之前
from tools._envinit import setup_env  # noqa: E402
setup_env()

import skidl
from skidl import Part, Net, set_default_tool, KICAD10

set_default_tool(KICAD10)

print("=" * 60)
print("SKiDL + KiCad 联动测试")
print("=" * 60)

# 1. Symbol 库搜索路径
print("\n--- 1. Symbol 库搜索路径 ---")
paths = skidl.lib_search_paths.get("kicad10", [])
for p in paths:
    print(f"  {p}")
if not paths:
    print("  ✗ 无搜索路径，检查 KICAD10_SYMBOL_DIR 环境变量")
    sys.exit(1)

# 2. 实例化器件
print("\n--- 2. 从 KiCad Device 库实例化器件 ---")
try:
    r1 = Part("Device", "R", value="4.7k")
    r2 = Part("Device", "R", value="1k")
    c1 = Part("Device", "C", value="10uF")
    print(f"  R1: {r1.ref} = {r1.value}  pins: {[(p.name, p.num) for p in r1.pins]}")
    print(f"  R2: {r2.ref} = {r2.value}")
    print(f"  C1: {c1.ref} = {c1.value}  pins: {[(p.name, p.num) for p in c1.pins]}")
    print("  ✓ KiCad symbol 库加载成功")
except Exception as e:
    print(f"  ✗ 失败: {type(e).__name__}: {e}")
    sys.exit(1)

# 3. 构建分压电路
print("\n--- 3. 构建分压电路 ---")
vin = Net("VIN"); gnd = Net("GND"); vout = Net("VOUT")
vin += r1[1]
gnd += r2[2]
vout += r1[2], r2[1]
print(f"  {r1.ref} ({r1.value}): {r1[1].net.name} ←→ {r1[2].net.name}")
print(f"  {r2.ref} ({r2.value}): {r2[1].net.name} ←→ {r2[2].net.name}")

# 4. ERC
print("\n--- 4. ERC 电气规则检查 ---")
try:
    skidl.ERC()
    print("  ✓ ERC 通过")
except Exception as e:
    print(f"  ✗ ERC 错误: {e}")

# 5. KiCad 网表
out_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print("\n--- 5. 生成 KiCad 网表 ---")
netlist_path = os.path.join(out_dir, "circuits", "divider_netlist.net")
try:
    skidl.generate_netlist(file_=netlist_path)
    print(f"  ✓ {netlist_path}")
except Exception as e:
    print(f"  ✗ 网表生成失败: {type(e).__name__}: {e}")

# 6. KiCad 原理图
# ⚠ 必须传 top_name（踩坑 #12：不传会用脚本名）
print("\n--- 6. 生成 KiCad 原理图 ---")
sch_dir = os.path.join(out_dir, "circuits")
sch_name = "test_skidl_kicad"
sch_file = os.path.join(sch_dir, sch_name + ".kicad_sch")
try:
    if os.path.exists(sch_file):
        os.remove(sch_file)
    skidl.generate_schematic(filepath=sch_dir, top_name=sch_name)
    if os.path.exists(sch_file):
        print(f"  ✓ {sch_file}")
    else:
        print(f"  ? 未找到 .kicad_sch 文件")
except Exception as e:
    print(f"  ✗ 原理图生成失败: {type(e).__name__}: {e}")
    import traceback; traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
