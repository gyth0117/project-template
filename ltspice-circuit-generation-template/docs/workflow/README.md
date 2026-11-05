# Codex workflow

## 1. Product intake

Write the user's product-level request to `requirements/product-brief.md`.
Do not ask for topology or component values yet.

## 2. System research and clarification

Research existing implementations, typical topologies, LTspice references, and
part routes. Then use brainstorming and grill-with-docs only for remaining
product decisions. Store technical decisions in `requirements/decisions.json`
and ADRs.

## 3. Features

Ask only whether the user sees one function or multiple independent functions.
For each feature:

1. write `research.md`;
2. pass the feature research gate;
3. write `spec.md`;
4. write `topology.json`;
5. choose a validated `.asc` or run `circuitgen generate`.

Internal blocks and `.subckt` boundaries are agent decisions.

## 4. Schematic and netlist gate

1. Read LTspice MCP `SCHEMATIC-REFERENCE.md` before any `.asc` geometry change.
2. Use MCP on a staging file.
3. Generate the netlist and compare it with `topology.json`.
4. Capture the LTspice GUI and inspect the actual displayed document.
5. Record each repair in `repair-ledger.jsonl`.

Practical commands:

```powershell
pwsh tools\capture_ltspice.ps1 `
  -ProcessId <pid> `
  -Document <design.asc> `
  -DisplayedSha256 <hash returned by MCP get_design_content> `
  -Output <screenshots\fit.png> `
  -ZoomMode fit

uv run circuitgen budget record `
  --ledger repair-ledger.jsonl `
  --budget-key <feature-id + topology-hash + repair-cycle-id> `
  --attempt 1 `
  --revision r002 `
  --before-hash sha256:... `
  --after-hash sha256:... `
  --trigger netlist-mismatch `
  --hypothesis "wire attached to wrong pin"
```

`capture_ltspice.ps1` refuses to capture when the MCP displayed content hash
does not match the document on disk.

Attempt 0 is the initial candidate. Attempts 1-3 are the only automated
repairs. If attempt 3 fails, write `HANDOFF.md`; do not modify the schematic
again.

## 5. Simulation and report

```powershell
uv run circuitgen run `
  --topology <topology.json> `
  --params <params.json> `
  --requirements <report-requirements.json> `
  --run-dir <run-dir>
```

The report must contain exactly the requirements requested by the user, with
current-RAW waveform evidence for every electrical requirement.

## 6. Optimization

```powershell
uv run circuitgen optimize `
  --topology <topology.json> `
  --params <params.json> `
  --requirements <report-requirements.json> `
  --config <optimization.json> `
  --run-dir <optimization-dir>
```

All requirement failures are penalties. The optimizer cannot trade away an
unrelated requirement to improve the selected objective.

## 7. Lessons

After a feature completes or the third repair fails, write a candidate lesson
under `lessons/project/`. Promote it to `lessons/template/` only after evidence
from independent features or revisions.

