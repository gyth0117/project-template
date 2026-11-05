"""SKiDL 环境变量初始化 —— 必须作为第一个 import 在任何 import skidl / import pyspice 之前加载。

用法（在每个用到 SKiDL/PySPICE 的脚本最开头写）：
    import os, sys
    PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, PROJ_ROOT)
    from tools._envinit import setup_env   # ← 在 import skidl 之前！
    setup_env()

做两件事：
  1) 注入 KICAD10_SYMBOL_DIR 等环境变量（避免新终端没继承时报错）
  2) 配置 SKiDL 的日志目录，避免 SKiDL 默认在"当前工作目录"写 .log/.erc 文件
     （沙箱/只读目录时会 Permission denied）
"""
import os


def _patch_skidl_logger_to_temp():
    """把 SKiDL 的 SkidlLogFileHandler 输出目录改到 %TEMP%，避免只读目录的 PermissionError。

    必须在 import skidl.logger 之后（import skidl 之后）调用。
    原理：skidl 生成日志路径是 <script_dir>/<script_name>.log，
    script_dir 可能是只读目录或沙箱禁止写的目录。
    我们 monkey-patch __init__ 把传入的 filename 改写到临时目录。
    """
    try:
        import logging
        import tempfile
        log_dir = os.path.join(tempfile.gettempdir(), "skidl_logs")
        os.makedirs(log_dir, exist_ok=True)

        from skidl import logger as _skidl_logger
        _Original = _skidl_logger.SkidlLogFileHandler

        def _patched_init(self, *args, **kwargs):
            filename = kwargs.get("filename") or (args[0] if args else None)
            if filename:
                base = os.path.basename(filename)
                # 加 pid 防止多进程并发写
                new_path = os.path.join(log_dir, f"pid{os.getpid()}_{base}")
                if filename in kwargs:
                    kwargs["filename"] = new_path
                elif args:
                    args = (new_path,) + args[1:]
                # 额外的保险：把 cwd 可能用作日志基路径的场景也重定向
                try:
                    return _Original.__init__(self, *args, **kwargs)
                except PermissionError:
                    # 真失败就 fallback 到 NullHandler 行为，让日志去 stderr
                    logging.NullHandler.__init__(self)
                    self.filename = None
                    return
            return _Original.__init__(self, *args, **kwargs)

        _Original.__init__ = _patched_init

        # 还要修它的 filters 属性缺失问题（我们之前报错里见过 AttributeError: no attribute 'filters'）
        # 看栈里是 SkidlLogFileHandler 对象调用 filters 失败了。加一个 property 兜底
        if not hasattr(_Original, "filters"):
            def _get_filters(self):
                if not hasattr(self, "_filters_patch"):
                    self._filters_patch = []
                return self._filters_patch
            _Original.filters = property(_get_filters)

    except Exception:
        # 不影响主流程
        pass


def setup_env():
    # --- 1. KiCad symbol 库路径（用户级环境变量可能没继承进当前 shell，硬备份） ---
    os.environ.setdefault("KICAD10_SYMBOL_DIR",
                          r"C:\Program Files\KiCad\10.0\share\kicad\symbols")
    # SKiDL 2.3.0 会依次尝试 KICAD10、KICAD9、…、KICAD_SYMBOL_DIR，保险起见多设几个
    for v in ("9", "8", "7", "6", ""):
        var = f"KICAD{v}_SYMBOL_DIR" if v else "KICAD_SYMBOL_DIR"
        if var not in os.environ:
            os.environ[var] = os.environ["KICAD10_SYMBOL_DIR"]

    # --- 2. ngspice 路径 ---
    os.environ.setdefault("PATH", "")
    ngspice_bin = r"C:\Spice64\bin"
    if ngspice_bin not in os.environ["PATH"]:
        os.environ["PATH"] = ngspice_bin + os.pathsep + os.environ["PATH"]

    # --- 3. 把 SKiDL 的日志目录改到 %TEMP% （SKiDL import 后再 patch 它的 logger）---
    #   注意：这个 patch 依赖 skidl logger 模块已经被 import。
    #   所以调用者必须:
    #     1) import skidl  （触发 skidl.logger 的加载）
    #     2) 然后再 setup_env()
    #   为了简单,我们在这里触发一次 import skidl (但先设好 env 变量),然后 patch。
    try:
        import skidl as _  # noqa: F401  (触发 logger 加载)
    except Exception:
        pass
    _patch_skidl_logger_to_temp()

    # --- 4. 如果当前工作目录不可写，切换到临时目录 ---
    try:
        if not os.access(os.getcwd(), os.W_OK):
            import tempfile
            os.chdir(tempfile.gettempdir())
    except OSError:
        pass
