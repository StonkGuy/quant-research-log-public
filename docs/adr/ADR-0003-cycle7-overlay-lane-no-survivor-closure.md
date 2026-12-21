# ADR-0003: Cycle 7 Overlay Lane Closed With No Survivor

Date: 2026-03-13
Status: accepted
Decision Type: closure
Decision Code: cycle7_no_survivor_closure

## Context

The full legal cycle-7 rerun for `TAR`, `CCV`, and `CFRG` was completed on the
repaired full common window after the raw archive gate and canonical feature QC
were both clean. The repo already contains the signed-style closure memo under
`docs/decisions/alpha_overlay_verdict_2026-03-12.md`; this ADR makes the same
verdict durable in the ADR catalog.

## Decision

Close the current frozen cycle-7 overlay lane with no promotable survivor.

No child earns shadow promotion. No child is approved for live consideration.
The current `TAR` / `CCV` / `CFRG` contract is closed under the existing frozen
BFRTC rules.

## Evidence

- Artifact: `results/multi_market_research/2026-03-12/cycle7_bfrtc_overlay_factory_results.md`
- SHA-256: `284f01e883c63fbcecc04337e702d60ce14cae94021e540a8b784a9944e233b0`
- Artifact: `results/multi_market_research/2026-03-12/cycle7_bfrtc_overlay_factory_metrics.json`
- SHA-256: `16ca8b5f52e774cfa7acf478559a663b101f95fb1e6da4451d0b859f8fe041af`
- Artifact: `results/multi_market_research/2026-03-12/cycle7_bfrtc_overlay_factory_summary.csv`
- SHA-256: `0c960ecb7b0920fa5b5b8bfde63a5b2b6d306e5158fe329159f0322a8e02784e`
- Window: `2020-09-01 00:00:00+00:00` -> `2026-02-28 23:59:59+00:00`
- Best child: `ccv_equal_weight`
  - Sharpe: `1.5799`
  - annual return: `67.47%`
  - max drawdown: `-33.07%`
  - trade events: `1565`
- Frozen baseline: `basis_crowding_veto_15`
  - Sharpe: `1.5789`
  - annual return: `67.42%`
  - max drawdown: `-33.07%`
  - trade events: `1527`
- `2x` cost Sharpe:
  - child: `1.1418`
  - baseline: `1.1480`
- Audit status after the harness fix:
  - feature timing: green
  - randomized timestamp test: green
  - binding remaining failure: break-the-pipeline gate still fails
- Supporting memo: `docs/decisions/alpha_overlay_verdict_2026-03-12.md`
- Supporting audit memo: `docs/decisions/overlay_audit_root_cause.md`

## Why This Is A Hard Closure

- The best child uplift over baseline is marginal.
- The best child is weaker than baseline under `2x` costs.
- The surviving audit disqualifier is still real after the checklist-harness
  repair.
- The lane has already consumed the full legal rerun on the frozen contract.

## Consequences

- Do not reopen the current `TAR` / `CCV` / `CFRG` lane under the same frozen
  contract.
- Keep `basis_crowding_veto_15` observational only.
- Keep the overlay lane classified as `killed_by_no_promotable_survivor` and
  `closed_under_current_contract`.

## Reopen Conditions

Reopen is blocked unless one of the following exists:

1. An approved, causally orthogonal overlay intake that does not mutate the
   closed contract by stealth.
2. A confirmed weights, costs, or audit bug memo tied to a tagged bug-fix hash
   and invalidated artifact lineage.
