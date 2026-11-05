from __future__ import annotations

from html import escape

import numpy as np


def _downsample(x: np.ndarray, y: np.ndarray, limit: int = 1200) -> tuple[np.ndarray, np.ndarray]:
    if x.size <= limit:
        return x, y
    indices = np.linspace(0, x.size - 1, limit, dtype=int)
    return x[indices], y[indices]


def render_svg(
    x: np.ndarray,
    y: np.ndarray,
    title: str,
    x_label: str,
    y_label: str,
    width: int = 720,
    height: int = 360,
) -> str:
    x_values = np.asarray(x, dtype=float).reshape(-1)
    y_values = np.asarray(y).reshape(-1)
    if x_values.size != y_values.size or x_values.size == 0:
        raise ValueError("waveform x and y must have the same non-zero length")
    if np.iscomplexobj(y_values):
        y_values = np.abs(y_values)
    else:
        y_values = y_values.astype(float)
    x_values, y_values = _downsample(x_values, y_values)

    margin_left = 72
    margin_right = 24
    margin_top = 42
    margin_bottom = 58
    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom

    use_log_x = bool(np.all(x_values > 0) and np.max(x_values) / np.min(x_values) >= 100)
    plot_x = np.log10(x_values) if use_log_x else x_values
    x_min = float(np.min(plot_x))
    x_max = float(np.max(plot_x))
    if x_max == x_min:
        x_max = x_min + 1.0
    y_min = float(np.min(y_values))
    y_max = float(np.max(y_values))
    if y_max == y_min:
        y_max = y_min + 1.0

    px = margin_left + (plot_x - x_min) / (x_max - x_min) * plot_width
    py = margin_top + (y_max - y_values) / (y_max - y_min) * plot_height
    points = " ".join(f"{xv:.2f},{yv:.2f}" for xv, yv in zip(px, py))
    zero_y = margin_top + (y_max / (y_max - y_min)) * plot_height
    zero_y = min(max(zero_y, margin_top), margin_top + plot_height)

    title_text = escape(title)
    x_label_text = escape(x_label)
    y_label_text = escape(y_label)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        '<rect width="100%" height="100%" fill="#ffffff"/>\n'
        f'<text x="{width / 2:.0f}" y="24" text-anchor="middle" '
        'font-family="Segoe UI, sans-serif" font-size="16" fill="#111827">'
        f"{title_text}</text>\n"
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" '
        f'y2="{margin_top + plot_height}" stroke="#374151"/>\n'
        f'<line x1="{margin_left}" y1="{margin_top + plot_height}" '
        f'x2="{margin_left + plot_width}" y2="{margin_top + plot_height}" '
        'stroke="#374151"/>\n'
        f'<line x1="{margin_left}" y1="{zero_y:.2f}" '
        f'x2="{margin_left + plot_width}" y2="{zero_y:.2f}" '
        'stroke="#d1d5db" stroke-dasharray="4 4"/>\n'
        f'<path d="M {points.replace(" ", " L ")}" fill="none" '
        'stroke="#0f766e" stroke-width="2"/>\n'
        f'<text x="{width / 2:.0f}" y="{height - 14}" text-anchor="middle" '
        'font-family="Segoe UI, sans-serif" font-size="13" fill="#111827">'
        f"{x_label_text}</text>\n"
        f'<text x="16" y="{height / 2:.0f}" text-anchor="middle" '
        'transform="rotate(-90 16 '
        f'{height / 2:.0f})" font-family="Segoe UI, sans-serif" '
        'font-size="13" fill="#111827">'
        f"{y_label_text}</text>\n"
        "</svg>\n"
    )

