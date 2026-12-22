# REPORT

## Cycle 418 — XAU/USD corrected-cost re-run on GC futures

- Corrected RT cost from 0.000237 (wrong: RT_cost/notional) to 0.000200 (RT_cost/account).
- GC (full gold, 100 oz) hourly zscore_mr across US (13-20 UTC), EU (7-14 UTC), and US+EU stacks.
- Grid: W=[240,480,720,960] z=[1.5,2.0,2.5] H=[8,16] RS=[0.25,0.375,0.5,0.625,0.75]
- Only us_eu W=720 H=8 z=2.5 passes val+holdout gate. US-only and EU-only fail independently.
- Best: us_eu rs=0.25, EV=$196/attempt (+30% vs c415's $151), pass=72.5%, payout=69.5%, hold t=1.80.
- Verdict: `stronger_than_c415` — corrected cost confirms and strengthens the edge.
- Full report: `results/multi_market_research/cycle418_xauusd_correctedcost/verdict.json`

## Cycle 330 — Coinalyze liquidation spikes: widened to 6-symbol .a aggregate

- Density-fix sequel to Cycle 329 — widens to 6-symbol .a all-exchange aggregate.
- Symbols: btcusdt, ethusdt, solusdt, dogeusdt, linkusdt, avaxusdt
- Overall verdict: `alpha_positive`
- Verdicts by candidate: {'liq_total_spike_reversion': 'alpha_positive', 'liq_directional_asymmetry': 'stillborn_insufficient_density', 'liq_vol_adjusted_spike': 'alpha_positive'}
- Full report: `results/multi_market_research/cycle330_coinalyze_liq_widened/REPORT.md`
