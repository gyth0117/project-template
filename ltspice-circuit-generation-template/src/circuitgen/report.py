from __future__ import annotations

import html
import json
import math
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from .requirements import evaluate_requirement
from .waveform import render_svg


def _find_trace(traces: Mapping[str, np.ndarray], name: str) -> np.ndarray | None:
    wanted = name.casefold()
    for trace_name, values in traces.items():
        if trace_name.casefold() == wanted:
            return np.asarray(values)
    return None


def _axis_traces(traces: Mapping[str, np.ndarray]) -> list[tuple[str, np.ndarray]]:
    axes: list[tuple[str, np.ndarray]] = []
    for name in ("frequency", "time"):
        values = _find_trace(traces, name)
        if values is not None:
            axes.append((name, values))
    if not axes:
        raise ValueError("simulation does not contain a frequency or time axis")
    return axes


def _format_value(value: float, unit: str) -> str:
    if not math.isfinite(value):
        return f"{value} {unit}".strip()
    return f"{value:.6g} {unit}".strip()


def build_report_from_waveforms(
    *,
    traces: Mapping[str, np.ndarray],
    requirements_path: str | Path,
    output_dir: str | Path,
    title: str = "Circuit Prototype Report",
    run_id: str = "",
) -> dict[str, Any]:
    requirements_data = json.loads(
        Path(requirements_path).read_text(encoding="utf-8")
    )
    requirements = list(requirements_data.get("requirements", []))
    if not requirements:
        raise ValueError("report requirements file contains no requirements")
    axes = _axis_traces(traces)
    output = Path(output_dir)
    waveform_dir = output / "evidence" / "waveforms"
    measurement_dir = output / "evidence" / "measurements"
    waveform_dir.mkdir(parents=True, exist_ok=True)
    measurement_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    cards: list[str] = []
    for requirement in requirements:
        requirement_id = str(requirement.get("id", "RQ"))
        probe = str(requirement.get("probe", ""))
        y_values = _find_trace(traces, probe)
        if y_values is None:
            raise ValueError(f"{requirement_id}: signal not found: {probe}")
        axis_name = "frequency" if "frequency" in {name for name, _ in axes} else axes[0][0]
        if requirement.get("axis"):
            axis_name = str(requirement["axis"]).casefold()
        x_values = _find_trace(traces, axis_name)
        if x_values is None:
            raise ValueError(f"{requirement_id}: axis {axis_name!r} is missing")

        result = evaluate_requirement(requirement, x_values, y_values)
        result["analysis"] = str(requirement.get("analysis", axis_name))
        result["run_id"] = run_id
        result["waveform_evidence"] = None
        if bool(requirement.get("waveform_required", True)):
            x_label = "Frequency (Hz)" if axis_name == "frequency" else "Time (s)"
            display_values = np.abs(y_values) if np.iscomplexobj(y_values) else y_values
            svg = render_svg(
                x=np.real(np.asarray(x_values)),
                y=np.asarray(display_values),
                title=str(requirement.get("description", requirement_id)),
                x_label=x_label,
                y_label=f"{probe} ({result['unit']})" if result["unit"] else probe,
            )
            svg_path = waveform_dir / f"{requirement_id}.svg"
            svg_path.write_text(svg, encoding="utf-8")
            result["waveform_evidence"] = str(
                svg_path.relative_to(output).as_posix()
            )
            measurement_path = measurement_dir / f"{requirement_id}.json"
            measurement_path.write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            cards.append(
                '<section class="requirement">'
                f"<h2>{html.escape(requirement_id)}: "
                f"{html.escape(str(requirement.get('description', '')))}</h2>"
                f"<p class=\"{'pass' if result['passed'] else 'fail'}\">"
                f"{html.escape(_format_value(result['value'], result['unit']))} "
                f"{'PASS' if result['passed'] else 'FAIL'}</p>"
                f"{svg}"
                "</section>"
            )
        results.append(result)

    summary = {
        "title": title,
        "run_id": run_id,
        "requirements": results,
        "all_passed": all(item["passed"] for item in results),
    }
    (output / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    document = (
        "<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(title)}</title>"
        "<style>"
        "body{font-family:Segoe UI,Microsoft YaHei,sans-serif;margin:32px;"
        "background:#f8fafc;color:#0f172a}"
        "main{max-width:900px;margin:auto}"
        ".requirement{background:white;border:1px solid #dbe4ee;border-radius:8px;"
        "padding:20px;margin:20px 0}"
        "h1{font-size:26px}h2{font-size:17px}"
        ".pass{color:#047857;font-weight:700}.fail{color:#b91c1c;font-weight:700}"
        "svg{max-width:100%;height:auto}"
        "</style></head><body><main>"
        f"<h1>{html.escape(title)}</h1>"
        f"<p>Run ID: {html.escape(run_id)}</p>"
        + "".join(cards)
        + "</main></body></html>\n"
    )
    (output / "report.html").write_text(document, encoding="utf-8")
    return summary


def collect_raw_traces(raw_reader, probe_names: list[str]) -> dict[str, np.ndarray]:
    traces: dict[str, np.ndarray] = {}
    names = list(raw_reader.get_trace_names())
    wanted = {"frequency", "time", *probe_names}
    for name in names:
        if name.casefold() not in {item.casefold() for item in wanted}:
            continue
        traces[name] = raw_reader.get_wave(name)
    return traces

