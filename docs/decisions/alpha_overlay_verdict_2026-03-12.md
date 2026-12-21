# Alpha Overlay Verdict — 2026-03-12

Date: `2026-03-12 20:31 UTC`

Verdict Code: `killed_by_no_survivor`
Lane Status: `closed_under_current_contract`

Common Window:
- Start: `2020-09-01 00:00:00+00:00`
- End: `2026-02-28 23:59:59+00:00`

Best Child:
- ID: `ccv_equal_weight`
- Same-window Sharpe: `1.5799`
- Same-window annual return: `67.47%`
- Same-window max drawdown: `-33.07%`
- Same-window trade events: `1565`

Baseline:
- ID: `basis_crowding_veto_15`
- Same-window Sharpe: `1.5789`
- Same-window annual return: `67.42%`
- Same-window max drawdown: `-33.07%`
- Same-window trade events: `1527`

Stress And Audit:
- `2x` cost Sharpe:
  - child: `1.1418`
  - baseline: `1.1480`
- Lookahead:
  - best child `lookahead_pass = false`
  - feature timing and randomized timestamps are green after the audit-harness repair
  - binding failure: the break-the-pipeline audit still does not pass

Decision:
- No overlay child is promotable.
- The best raw-metric child uplift is marginal, loses to the frozen baseline
  under `2x` cost stress, and still fails the overlay lookahead audit.
- The legal cycle-7 overlay lane is therefore closed for promotion.
- Audit triage is complete:
  the checklist bug lived in the harness, not in confirmed feature timing.
- The lane still remains closed under the current frozen contract because the
  best child is economically marginal and still fails the binding
  break-the-pipeline gate.

Artifacts:
- `results/multi_market_research/2026-03-12/cycle7_bfrtc_overlay_factory_summary.csv`
  - SHA-256: `0c960ecb7b0920fa5b5b8bfde63a5b2b6d306e5158fe329159f0322a8e02784e`
- `results/multi_market_research/2026-03-12/cycle7_bfrtc_overlay_factory_results.md`
  - SHA-256: `284f01e883c63fbcecc04337e702d60ce14cae94021e540a8b784a9944e233b0`
- `results/multi_market_research/2026-03-12/cycle7_bfrtc_overlay_factory_metrics.json`
  - SHA-256: `16ca8b5f52e774cfa7acf478559a663b101f95fb1e6da4451d0b859f8fe041af`
- `docs/decisions/overlay_audit_root_cause.md`
  - classification: `confirmed_audit_harness_bug`
