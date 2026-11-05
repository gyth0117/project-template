from __future__ import annotations

from pathlib import Path

from circuitgen.env import check_environment


def test_environment_check_reports_missing_ltspice(tmp_path) -> None:
    result = check_environment(
        ltspice_path=tmp_path / "LTspice.exe",
        require_ltspice=True,
    )

    assert result["ok"] is False
    assert any("LTspice" in error for error in result["errors"])


def test_environment_check_accepts_existing_ltspice(tmp_path) -> None:
    executable = tmp_path / "LTspice.exe"
    executable.write_bytes(b"fixture")

    result = check_environment(ltspice_path=executable, require_ltspice=True)

    assert result["ltspice"]["exists"] is True
    assert not any("LTspice" in error for error in result["errors"])

