# ADR-0002: First Archive-Backed 1h Overlay Pack Rejected

Date: 2026-03-13
Status: accepted
Decision Type: rejection
Decision Code: first_archive_backed_1h_overlay_rejection

## Context

The first legal archive-backed `1h` aggressor-flow overlay study on the frozen
`basis_crowding_veto_15` sleeve was completed on the bounded common
archive-covered slice. The question was whether the new archive-derived flow
information created a promotable confirm, veto, or size overlay without
retuning BFRTC core logic.

## Decision

Reject the first archive-backed `1h` overlay pack as a promotable alpha lane.

The pack remains a stored negative benchmark only. It does not earn shadow
promotion, and it does not justify a same-information-set rerun.

## Evidence

- Artifact: `results/multi_market_research/2026-03-10/cycle6_bfrtc_flow_overlay_v2_results.md`
- SHA-256: `73bc182a97755a0e07baf3ecc4b21dee112005a0c2be3494e9cebf8a4af2ab8d`
- Artifact: `results/multi_market_research/2026-03-10/cycle6_bfrtc_flow_overlay_v2_metrics.json`
- SHA-256: `f4a3ed2743c127c7cffbe7b442e342b19c4fa03fd0d1a72c619c269fa694448d`
- Artifact: `results/multi_market_research/2026-03-10/cycle6_bfrtc_flow_overlay_v2_summary.csv`
- SHA-256: `83f0a21bb5339ac76c98c6c652a93086e3d52ea27fb2aac1d68297deb0ad03d3`
- Evaluation window: `2026-01-01 08:00:00+00:00` -> `2026-03-09 00:00:00+00:00`
- Frozen baseline: `baseline_basis_veto_15`
  - Sharpe: `1.4514603900013074`
  - annual return: `0.23948082533147708`
  - max drawdown: `-0.07844704275652636`
  - trade events: `49`
- Best actual overlay: `supportive_confirm_1h`
  - Sharpe: `0.7067629219144406`
  - annual return: `0.13589631077742537`
  - max drawdown: `-0.09401881122391642`
  - trade events: `220`
  - `2x` cost Sharpe: `-2.6384785783321125`
  - `3x` cost Sharpe: `-5.92372110773705`
- Stored audit result for the first pack:
  - signal shift check: `true`
  - break-the-pipeline: `true`
  - randomized timestamp change: `true`

## Why This Is A Hard Rejection

- No overlay beat the frozen basis-veto baseline on the tested slice.
- The best overlay was materially weaker than baseline before cost stress.
- The best overlay collapsed under `2x` and `3x` cost stress.
- Higher trade count did not translate into better economics.

## Consequences

- Treat this pack as the first archive-backed negative benchmark.
- Do not present `supportive_confirm_1h` as a survivor.
- Do not rerun the same `1h` flow logic on the same information set and call it
  new evidence.

## Reopen Conditions

Reopen is blocked unless one of the following exists:

1. A confirmed causal invalidation memo tied to a bug-fix hash and invalidated
   artifact lineage.
2. A new, causally distinct flow or state family that materially changes the
   information set rather than replaying the same overlay logic.
