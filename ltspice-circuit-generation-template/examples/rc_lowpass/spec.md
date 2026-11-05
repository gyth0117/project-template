# RC low-pass prototype spec

## User requirement

Build a single-function first-order low-pass filter Prototype and report:

- voltage gain at 100 Hz;
- attenuation at 1 kHz.

Both results must include waveform evidence from the latest RAW file.

## Technical interpretation

- Input: ideal AC source with 1 V amplitude.
- Source impedance: 0 ohm for this toolchain example.
- Load: open circuit.
- Topology: series R and shunt C to ground.
- Analysis: `.ac dec 100 10 10k`.

## Non-goals

- No thermal, aging, EMC, tolerance-corner, or production-reliability analysis.
- No PCB, BOM, or manufacturing output.

## Acceptance

- `RQ-001`: gain at 100 Hz is at least -3 dB.
- `RQ-002`: gain at 1 kHz is at most -12 dB.
- Both requirements have current-run SVG waveform evidence in `report.html`.

