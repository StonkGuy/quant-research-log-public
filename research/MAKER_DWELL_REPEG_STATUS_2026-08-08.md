# Maker dwell / re-peg status — 2026-08-08

This is a measurement status update, not a routing experiment. No live setting,
order, position, or leverage value was changed.

## Fresh VPS evidence

Read-only snapshot: `data/raw/vps_fill_telemetry_20260808/fill_telemetry.jsonl`

- 36 raw telemetry rows from 2026-08-06 08:17 UTC through 2026-08-08 08:16 UTC;
  35 remain after excluding one impossible quantity row.
- 14 maker-filled rows, 10 maker-residue rows, 7 timeout fallbacks, 4 maker
  exceptions, 1 below-venue-minimum skip.
- After anomaly exclusion, notional-weighted maker share is **77.9%** (notional figures
  [redacted]). 21 valid rows have a fill price; measured slippage is **-3.47
  bp** notional-weighted.
- Maker dwell observations: 26, median 26.5 seconds, 75th percentile 179.6
  seconds. This still does not identify the causal effect of changing dwell or
  re-pegging: there is no randomized routing comparison and the sample is far
  below the pre-registered few-hundred-row threshold.

## New integrity blocker

One LINK `maker_residue` row at 2026-08-08 04:25 UTC reports:

- requested quantity: `0.000216`
- filled quantity: `200.7`
- fill ratio: `929166.7%`
- fill price: `$8.24426`
- reported notional: `[redacted]`

That violates the physical invariant `0 <= filled_quantity <= requested_quantity`
and makes the current notional/slippage sample unfit for comparing dwell or
re-peg. The likely seam is a Hyperliquid quantity-unit mismatch between the
create-order response and the request; it is not safe to infer which side is
wrong from this row alone.

## Decision

`dwell_vs_repeg`: **blocked on telemetry integrity and sample size**.

Do not lengthen dwell, re-peg, or tune maker thresholds. First repair the
quantity-unit seam, add a fail-closed telemetry anomaly field for impossible
fill ratios, and collect at least 200 valid market-order rows with measured
fill prices. Then pre-register a small routing comparison (current 180-second
dwell versus one fixed alternative) and evaluate maker share, slippage,
residue cost, adverse selection, and net execution cost. No strategy Sharpe
claim is permitted before that comparison.
