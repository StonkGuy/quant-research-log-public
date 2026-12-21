# Findings — daily-horizon direction executed session-flat (2026-08-06)

Pre-registration: `SESSION_DIRECTION_PREREG_2026-08-06.md`. Code:
`research/e8_session_direction.py`. Nothing deployed; no `execution/` file touched.

## Verdict: null. The cell is closed.

| signal | n | net bp/trade | Sharpe | 2015-21 | 2022-26 | beta pct | outcome |
|---|---|---|---|---|---|---|---|
| always-long session (control) | 6,660 | **+2.30** | **+0.342** | — | — | — | the benchmark |
| turn_of_month | 1,249 | +2.65 | +0.187 | +0.500 | −0.032 | 0.48 | era sign flips |
| tsmom_5 | 6,636 | −2.39 | −0.392 | −0.468 | −0.392 | — | negative both eras |
| tsmom_20 | 6,580 | −1.42 | −0.227 | −0.411 | −0.138 | — | negative both eras |
| tsmom_60 | 6,420 | −1.88 | −0.302 | −0.296 | −0.346 | — | negative both eras |
| low_vol | 2,195 | +1.68 | +0.234 | +0.232 | +0.269 | 0.47 | is its own beta |

Universe `ym` (2015-01→2026-03, 11y), `mnq` (2019-05→2026-06), `mym`, `mes`. Costs from
`gauntlet.COST_BP_RT`. Zero swap by construction. Nothing reached the gauntlet: every
family failed a pre-registered screen first.

## The two results that actually matter

**1. The beta control did its job, and it was necessary.** `low_vol` posts a positive
Sharpe in *both* eras — it passes the both-eras rule cleanly and looks like a survivor.
It is not one. Against 200 always-long books truncated to the same time-in-market it
lands at the **47th percentile**: literally the median random selection of long
session-days. `turn_of_month` is the same story at the 48th percentile. Both are equity
beta with a calendar drawn on top. Without this control both would have gone to the
gauntlet and `low_vol` would have had a live chance of passing it, because every check in
the harness asks "is this real?" and none of them asks "is this just long?".

**2. The negative TSMOM row is cost, not a hidden reversal.** Momentum is negative at all
three windows, on both eras, on all four instruments — consistent enough to be tempting.
It is not an inverted edge: gross is **−1.26bp** and the mirror nets **+0.14bp/trade at
+0.023 Sharpe**, era-split +0.108 / −0.034. The mirror was priced rather than waved away,
and it sits inside the same dead zone as the closed 5m family. No fourth signal was
invented after seeing the table, per the pre-registration.

## What this closes

The cost argument for continuing the E8 search is now exhausted. The reasoning that opened
this cell was sound and is confirmed by the control row: session-flat execution really does
give a ~45-85x margin over the round turn, and the always-long book really does clear its
own cost (+2.30 net bp/trade). **Cost was never the reason the E8 families died — and now
that a cell exists where cost is irrelevant, there is still no signal.**

That is the honest conclusion: across gap-fade (closed), 5m intraday shapes (closed),
multi-night holds (swap-killed), the equity-index 4th leg (enumerated), ML on the pooled
panel (leave-one-out killed it) and now session-direction, **E8 has no strategy in owned
data.** The remaining moves are a new data source (the panel is 1m OHLCV and nothing else —
no order flow, no positioning, no term structure) or a different venue. Continuing to
re-slice these 26 parquets is not one of them.

## Caveat kept in view

The always-long session book at +0.342 Sharpe is real but is not deployable: it is equity
beta, and an 8% target against an 8% static drawdown cannot be reached reliably at that
Sharpe. It is recorded as a benchmark, not a lead.
