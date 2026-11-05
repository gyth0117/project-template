"""环境自检：Python / 依赖库 / ngspice / KiCad symbol 库 / 共享库路径。

新工程无需修改，直接运行：
    uv run python tools/check_env.py

应全部输出 [OK]。若 ngspice/KiCad 显示 [MISS]，按 README.md 安装并配环境变量。
"""
import os
import shutil
import sys


def check_python():
    print(f"Python: {sys.version.split()[0]}")
    print(f"  路径: {sys.executable}")
    if sys.version_info[:2] != (3, 12):
        print(f"  ⚠ 建议用 3.12（当前 {sys.version_info.major}.{sys.version_info.minor}）"
              f"，PySPICE/SKiDL 对 3.14 兼容性不足")


def check_libs():
    try:
        import skidl
        import numpy
        import scipy
        import optuna
        import matplotlib
        from skidl.pyspice import Circuit  # 确认 skidl↔pyspice 桥可用
        print(f"[OK]  依赖库: skidl {skidl.__version__}, numpy {numpy.__version__}, "
              f"scipy {scipy.__version__}, optuna {optuna.__version__}")
    except Exception as e:
        print(f"[FAIL] 依赖库导入失败: {e}")
        print("  提示：uv sync 安装依赖")


def check_ngspice():
    # 优先找 ngspice_con（控制台版，必需）
    p_con = shutil.which("ngspice_con") or (
        r"C:\Spice64\bin\ngspice_con.exe" if os.name == "nt" else None)
    p_int = shutil.which("ngspice")
    if p_con:
        print(f"[OK]  ngspice_con: {p_con}（子进程模式必需）")
    else:
        print(f"[MISS] ngspice_con 未找到（子进程模式需要）")
    if p_int:
        print(f"[INFO] ngspice: {p_int}（交互版，仅诊断用）")


def check_kicad():
    for v in ("10", "9", "8", "7", "6", ""):
        var = f"KICAD{v}_SYMBOL_DIR" if v else "KICAD_SYMBOL_DIR"
        d = os.environ.get(var)
        if d and os.path.isdir(d):
            syms = [f for f in os.listdir(d) if f.endswith(".kicad_sym")]
            print(f"[OK]  KiCad symbol 库 ({var}): {d} ({len(syms)} 个 .kicad_sym)")
            return
    print("[MISS] KiCad symbol 库未配置（KICAD10_SYMBOL_DIR 环境变量）")


def check_shared_lib():
    p = os.environ.get("NGSPICE_LIBRARY_PATH")
    ok = bool(p and os.path.isfile(p))
    status = "OK" if ok else "INFO"
    msg = p if p else "NGSPICE_LIBRARY_PATH 未设置"
    if p and not ok:
        msg += "（DLL 缺失，子进程模式不需要，共享库模式才需要）"
    print(f"[{status}] libngspice 共享库: {msg}")


if __name__ == "__main__":
    print("=" * 60)
    print("环境自检")
    print("=" * 60)
    check_python()
    print()
    check_libs()
    check_ngspice()
    check_kicad()
    check_shared_lib()
    print("\n环境就绪。")
