# ADR-0005: March 10 Continuation Redesign Killed

Date: 2026-03-13
Status: accepted
Decision Type: kill
Decision Code: march10_continuation_redesign_kill

## Context

The March 10 continuation redesign was the exact bounded rerun of the approved
continuation-first child families on real CME minute data under the frozen
TopstepX / Chicago contract. It was not a sandbox for broad exploration.

## Decision

Kill the March 10 continuation redesign.

The child families do not advance beyond Stage A and may not be relaunched
under the current contract.

## Evidence

- Artifact: `results/multi_market_research/2026-03-10/cycle6_dfme_redesign_results.md`
- SHA-256: `a09b6a6eb2d95ac2247fe9e8e9f063e8af90df872f07f10aa074f3ddc5450aed`
- Artifact: `results/multi_market_research/2026-03-10/cycle6_dfme_redesign_screen.json`
- SHA-256: `09d8ac8b9560b6af1de2421bf2221a3a245192ffb56f2d69165384696c5e7c4a`
- Screened variants: `456`
- Stage A survivors: `0`
- Stage B actual-path evaluations: `0`
- Frozen control density: `0.141914` trades/day
- Representative top screen rows:
  - `f2_inside_open05_mid_ib2_b0_t67_h15`
    - trade count: `2`
    - trades/day: `0.007`
    - Sharpe: `1.523`
    - Stage A: `no`
  - `f3_gap_go_open10_mid_gap25_pb38_t67_h15`
    - trade count: `1`
    - trades/day: `0.003`
    - Sharpe: `0.920`
    - Stage A: `no`
- Current repo state summary:
  - March 10 continuation-child rerun remains killed
  - `456` variants, `0` Stage A survivors

## Why This Is A Hard Kill

- The redesign produced no Stage A survivors.
- The best headline rows were sparse to the point of non-credibility.
- The redesign did not earn even one actual-path evaluation.
- This is a contract failure, not a documentation gap.

## Consequences

- Do not relaunch the March 10 continuation child families.
- Treat `early_hold_micro_pullback`, `inside_bar_break_after_impulse`, and
  `gap_go_pullback` as dead families under the current prop maintenance policy.
- Preserve the exact March 10 control as the only binding continuation baseline.

## Reopen Conditions

Reopen is blocked unless both exist:

1. An approved new prop intake memo proving orthogonality versus the killed
   continuation family.
2. A bounded redesign contract that does not recycle the same family under new
   cosmetic parameter names.
