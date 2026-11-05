# 电路自动生成 / 仿真 / 参数优化工程（Codex 入口）

本工程由 `00_Project_Template\circuit-generation-template` 拷贝而来。
**工程细节全部在 `README.md`，动手前先读它，不要靠猜。**

## 硬性规则

1. **先调研后设计**：任何新电路拓扑，先检索专利/论文/教材/厂商资料，
   综述对比后把结论写入工程根目录 `research.md`，经用户确认才进入设计。
   跳过调研直接给拓扑 = 违规。详见 `.trae/skills/circuit-research-first/SKILL.md`。
2. **环境初始化顺序**：任何用到 SKiDL/PySPICE 的脚本，必须先
   `from tools._envinit import setup_env; setup_env()`，再 `import skidl`。
3. **Python 用 3.12（uv 管理），不要用系统 3.14**；ngspice 必须用
   `C:\Spice64\bin\ngspice_con.exe`（控制台版），不能用 `ngspice.exe`。
4. **通用文件不改**：`circuits/spice_utils.py`、`tools/_envinit.py`、
   `tools/check_env.py`、`tools/test_skidl_kicad.py`、`tools/diag_*.py` 直接复用。
   只改电路拓扑、指标和配置，改动范围见 README §2「文件分类」。
5. **新建业务文件用复制改名**，例如
   `circuits/example_amp.py` → `circuits/your_circuit.py`，不要从零写。

## 开发顺序

需求采集（`tools/collect_spec.py`）→ research.md → PySPICE 拓扑 → DC 工作点 →
AC/Tran 仿真 → SKiDL/KiCad 版 + ERC → 参数优化 → 回写原理图 + HTML 报告。
每步命令与改法见 README §4、§7。

## 环境自检

```powershell
uv venv --python 3.12
uv sync
uv run python tools\check_env.py
```

若 `ngspice` / `KiCad` 显示 `[MISS]`，按 README §1 配置环境变量后再继续。

在 Codex/TRAE 这类**管道捕获输出**的环境里跑脚本前，先设 `$env:PYTHONUTF8="1"`；
否则脚本里的 `✓/✗` 在 GBK 控制台会抛 `UnicodeEncodeError`（仅影响打印，不影响仿真）。
