# Pre-registration — Hyperliquid leverage decision audit, 2026-08-08

## Purpose

Resolve the stale-Sharpe sizing decision against a fresh, persisted snapshot of the two
VPS decision books and the leverage-refresh config. This is a read-only
risk audit. It cannot submit orders or modify the VPS.

## Fixed inputs

- Current config values and both configured decision paths, copied at 2026-08-08 after
  the 07:40 UTC refresh.
- Strategy references already established before this audit:
  - ungated-sleeve phase median `0.302` (diagnostic only; not transferable to production)
  - ungated-sleeve phase-0 `0.566` (diagnostic only)
  - production config prior `1.016`
- Live full-sample and EWMA estimates are reported with their uncertainty but cannot
  select the target because the sample is short and serially dependent.
- Volatility uses the production estimator: EWMA volatility times the paper-to-live
  multiplier, floored by the configured fraction of long-run volatility.

## Policies compared

No grid or optimization is allowed. For each fixed Sharpe estimate report:

1. configured drawdown-implied Kelly fraction
2. half Kelly
3. quarter Kelly, the repository default

Report both the unconstrained target and the target after the current 1x minimum and 5x
maximum. Also report expected log growth at the live target and each alternative.

## Decision rule

- The stale `1.016` prior remains unsupported if no current production-strategy audit
  reproduces it, but an ungated-sleeve estimate must not replace it.
- Repository risk law prefers quarter Kelly and caps ordinary use at half Kelly. The fixed
  action candidate is therefore a quarter-Kelly override applied through the production
  estimator, with the existing prior retained pending a valid production-book estimate.
- Persist and apply the current decay-guard multiplier after the production clamp.
- This audit may recommend a config change. It may not apply it or resize live positions.

## Output

Persist a machine-readable artifact with config/book/guard hashes, sample coverage, all fixed
assumptions, estimates, targets, growth, uncertainty, and an explicit action map.
