from __future__ import annotations

import numpy as np

from circuitgen.waveform import render_svg


def test_svg_contains_axes_path_and_labels() -> None:
    svg = render_svg(
        x=np.array([10.0, 100.0, 1000.0]),
        y=np.array([0.0, -1.0, -3.0]),
        title="Gain",
        x_label="Frequency (Hz)",
        y_label="Gain (dB)",
    )

    assert svg.startswith("<svg")
    assert "<path" in svg
    assert "Frequency (Hz)" in svg
    assert "Gain (dB)" in svg

