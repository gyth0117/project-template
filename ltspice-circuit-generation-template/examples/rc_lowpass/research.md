# RC low-pass feature research

## Scope

This example proves the minimum workflow:

- one user-visible feature: first-order RC low-pass filtering;
- one input and one output;
- AC frequency response only;
- no reliability, corner, thermal, or production qualification claim.

## Existing implementation

- LTspice's built-in passive RC examples and the official schematic reference
  show the same series-resistor/shunt-capacitor topology.
- The topology is a standard first-order low-pass filter:
  `Vin -> R -> Vout`, with `C` from `Vout` to ground.
- Transfer function: `Vout/Vin = 1 / (1 + j * 2*pi*f*R*C)`.

## Decision

The example uses the standard series-R/shunt-C topology because it is the
smallest circuit that exercises:

- coordinate generation without copying an existing `.asc`;
- parameterized component values;
- MCP/SpiceLib netlist comparison;
- an AC requirement and RAW waveform evidence.

## Parts snapshot

The example records real LCSC/JLC part-library entries in `parts.json`.
The availability snapshot is dated 2026-10-25 and is not a promise of live
stock. The capacitor entry was present in the LCSC library but reported zero
JLC stock at the snapshot time, so it is a library-valid example rather than
a production purchase recommendation.

