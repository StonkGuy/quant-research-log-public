# ADR-0004: ORB Redesign v1 Killed

Date: 2026-03-13
Status: accepted
Decision Type: kill
Decision Code: orb_redesign_v1_kill

## Context

The bounded ORB redesign v1 tested only the three legal MNQ event families
approved under the March 10 contract:

- `orb_break_hold`
- `orb_retest_accept`
- `opening_balance_break`

The explicit objective was to beat the frozen continuation control on profit
velocity without breaking path geometry.

## Decision

Kill ORB redesign v1.

The family does not advance to actual-path evaluation and is not legal to
mutate under the current contract.

## Evidence

- Artifact: `results/multi_market_research/2026-03-10/cycle6_orb_redesign_v1_results.md`
- SHA-256: `6d1fde8345a1e1174569ab741f7e5a6779844eaf9b2377499017cbb25dcf8585`
- Artifact: `results/multi_market_research/2026-03-10/cycle6_orb_redesign_v1_metrics.json`
- SHA-256: `8f0cade9ddb17fabb7466809d9371e4c3ba2b05506889e928467c8320db91469`
- Artifact: `results/multi_market_research/2026-03-10/cycle6_orb_redesign_v1_screen.json`
- SHA-256: `2bc75b1feee7613a81bf290dab0370a04f77b93507137c0f0e58716c129b1c7d`
- Metrics contract version: `2026-03-10.1`
- Screened variants: `104`
- Stage A survivors: `0`
- Stage B evaluations: `0`
- Best economics candidate: `opening_balance_break_open15_retest_atr0_t50_h15`
  - trade count: `21`
  - trades/day: `0.06930693069306931`
  - Sharpe: `1.0199946993267113`
  - profit factor: `1.7219115073701885`
- Best density candidate: `orb_break_hold_open10_h1_mid_t67_h15`
  - trade count: `48`
  - trades/day: `0.15841584158415842`
  - Sharpe: `1.2508457038338925`
  - profit factor: `1.5130902642937256`
- Stored acceptance gate for the redesign:
  - trades/day `>= 0.18`
  - trade_count `>= 60`
  - best_day_share_pct `<= 20`
  - annual_return `> 0`
  - profit_factor `> 1.05`
  - Sharpe `> 0`

## Why This Is A Hard Kill

- No candidate cleared Stage A.
- The best economics candidates were too sparse.
- The best density candidate still missed the density gate.
- No child earned actual-path evaluation rights.

## Consequences

- `orb_break_hold`, `orb_retest_accept`, and `opening_balance_break` remain
  blacklisted under the current prop contract.
- Do not mutate ORB redesign v1 and call it a fresh lane.
- Treat the stored ORB pack as negative evidence, not as a near-miss.

## Reopen Conditions

Reopen is blocked unless both exist:

1. An approved new prop intake memo proving orthogonality versus ORB v1.
2. A bounded redesign contract that is explicitly outside the killed ORB v1
   family rather than a parameter extension of it.
