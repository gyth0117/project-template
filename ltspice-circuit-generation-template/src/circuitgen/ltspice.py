from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RunResult:
    return_code: int
    asc_path: Path
    netlist_path: Path
    raw_path: Path
    log_path: Path


class LTspiceRunner:
    def __init__(self, executable: str | Path, timeout: float = 120.0) -> None:
        self.executable = Path(executable)
        self.timeout = timeout

    def _simulator(self):
        from spicelib.simulators.ltspice_simulator import LTspice

        return LTspice.create_from(self.executable)

    def create_netlist(self, asc_path: str | Path) -> Path:
        path = Path(asc_path).resolve()
        simulator = self._simulator()
        return simulator.create_netlist(
            path,
            timeout=self.timeout,
            cwd=path.parent,
            exe_log=True,
        )

    def run_asc(self, asc_path: str | Path) -> RunResult:
        path = Path(asc_path).resolve()
        netlist_path = self.create_netlist(path)
        simulator = self._simulator()
        return_code = simulator.run(
            netlist_path,
            timeout=self.timeout,
            cwd=netlist_path.parent,
            exe_log=True,
        )
        return RunResult(
            return_code=return_code,
            asc_path=path,
            netlist_path=netlist_path,
            raw_path=netlist_path.with_suffix(".raw"),
            log_path=netlist_path.with_suffix(".log"),
        )

    @staticmethod
    def read_raw(path: str | Path):
        from spicelib.raw.raw_read import RawRead

        return RawRead(path)

    @staticmethod
    def read_measures(path: str | Path):
        from spicelib.log.ltsteps import LTSpiceLogReader

        return LTSpiceLogReader(path)

    def read_trace(self, raw_path: str | Path, trace: str):
        reader = self.read_raw(raw_path)
        names = reader.get_trace_names()
        lookup = {name.casefold(): name for name in names}
        key = lookup.get(trace.casefold())
        if key is None:
            raise KeyError(
                f"trace {trace!r} not found; available traces: {sorted(names)}"
            )
        return reader.get_wave(key)

