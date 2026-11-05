# ADR 0001: LTspice + SpiceLib architecture

## Status

Accepted.

## Context

The old template needs PySPICE, SKiDL, KiCad, ngspice, and custom RAW parsing.
The target Prototype workflow only needs LTspice visualization, simulation,
parameter iteration, and a requirement report.

## Decision

- LTspice is the only default simulator.
- SpiceLib is the Python batch/run/RAW/log adapter.
- Codex MCP is the interactive GUI and diagnosis interface.
- MCP is not part of the scipy optimization loop.
- KiCad and ngspice are not dependencies.

## Consequences

The tool surface is smaller and visualization follows the user's primary
simulator. Complex schematic generation remains a known risk and is handled by
reference templates, coordinate generation, and three-repair handoff.

