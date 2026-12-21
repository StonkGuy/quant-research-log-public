# ADR-0001: Native Stage 8 Final Artifact Rejected For Deployment

Date: 2026-03-13
Status: accepted
Decision Type: rejection
Decision Code: native_stage8_final_rejection

## Context

The native Stage 8 final evaluation artifact already exists under the frozen
native test window. That artifact is the binding deployment decision point for
the original native stack, not a research suggestion.

## Decision

Reject the native Stage 8 ensemble as a deployable alpha strategy.

The artifact remains a negative benchmark only. It may be used to explain why
the native stack was rejected, but it may not be used as live approval,
paper-shadow promotion evidence, or a tuning surface.

## Evidence

- Artifact: `results/stage8_final_eval/latest_summary.json`
- SHA-256: `4a86b20931f0c076f4a40ec94f8368ed6113fd017920e3a2190924e8bb2bb3d7`
- Timeframe: `4h`
- Test window: `2025-01-01 00:00:00+00:00` -> `2026-03-08 08:00:00+00:00`
- Final scorecard: `1/12`
- Ensemble test Sharpe: `-0.31145927935531215`
- Ensemble test annual return: `-0.007281497485872257`
- Ensemble test max drawdown: `-0.03529994089603883`
- Ensemble test trade count: `24`
- `2x` cost stress result: `-0.5373`
- Lookahead audit fully passed: `false`
- Quarter-Kelly growth: `-0.0000`
- Prop-firm pass rate from the stored artifact: `0.0%`

## Why This Is A Hard Rejection

- The stored final artifact already opened the sacred native test period.
- The final score is decisively below the repo minimum bar.
- Test Sharpe is negative after costs.
- Trade count is too low to support a deployable claim.
- The stored audit result is not clean.
- Growth is non-positive even at quarter Kelly.

## Consequences

- Do not reopen `main.py final-eval` for tuning on this path.
- Do not treat the native Stage 8 stack as paper-shadow eligible.
- Use this artifact only as a rejection benchmark and cautionary reference.

## Reopen Conditions

Reopen is blocked unless all of the following exist:

1. An explicit causal invalidation memo showing the stored artifact is no longer
   valid.
2. A tagged bug-fix commit hash tied to that memo.
3. A replacement artifact lineage proving the old Stage 8 result was invalidated
   rather than merely outvoted by later preference.
