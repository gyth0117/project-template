from __future__ import annotations

import importlib.metadata
import os
import platform
import sys
from pathlib import Path
from typing import Any


DEFAULT_LTSPICE = Path(r"C:\Program Files\ADI\LTspice\LTspice.exe")


def default_ltspice_path() -> Path:
    override = os.environ.get("LTSPICE_EXE")
    return Path(override) if override else DEFAULT_LTSPICE


def check_environment(
    *,
    ltspice_path: str | Path | None = None,
    require_ltspice: bool = True,
) -> dict[str, Any]:
    executable = Path(ltspice_path) if ltspice_path is not None else default_ltspice_path()
    errors: list[str] = []
    warnings: list[str] = []
    if sys.version_info[:2] != (3, 12):
        warnings.append(
            f"expected Python 3.12, current is {sys.version_info.major}.{sys.version_info.minor}"
        )
    try:
        spicelib_version = importlib.metadata.version("spicelib")
    except importlib.metadata.PackageNotFoundError:
        spicelib_version = None
        errors.append("SpiceLib is not installed")
    if not executable.exists():
        message = f"LTspice executable not found: {executable}"
        if require_ltspice:
            errors.append(message)
        else:
            warnings.append(message)
    return {
        "ok": not errors,
        "platform": platform.platform(),
        "python": platform.python_version(),
        "spicelib": spicelib_version,
        "ltspice": {
            "path": str(executable),
            "exists": executable.exists(),
        },
        "errors": errors,
        "warnings": warnings,
    }

