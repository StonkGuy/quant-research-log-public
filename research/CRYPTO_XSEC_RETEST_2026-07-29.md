# c167/c168 Re-Test Under Maker Execution — PERMANENTLY CLOSED

**Date:** 2026-07-29
**Scripts:** `research/crypto_xsec_mr_maker_retest.py`, `research/crypto_xsec_mr_sparse.py`
**Raw output:** `results/crypto_xsec_retest/`
**Universe:** 15 Binance crypto perps, hourly, 2023-01-01 → 2026-05-31 (29,928 bars)

---

## Why this was reopened (Law 7, not a repeat)

The dead-end ledger entry carried an explicit reopening condition:

> c167, c168 | Crypto cross-sectional residual MR, hourly | **Cost wall** — "structurally
> destroyed by costs". Re-proven 2026-06 (c434d). **Reopens only with maker-fee venue +
> proven queue priority.**

**That condition has now been met.** Maker-first execution is deployed and verified live on
both HL canaries (2026-07-04): post-only ALO at the touch, 45s dwell, taker fallback.
Observed fills `crossed=false` at **~1.4 bp vs ~4.3 bp taker**, so round-turn cost falls
**8.6 bp → 2.8 bp**, a 3x reduction. There is also a mechanistic reason maker execution
should favour *this* family: mean reversion wants to buy weakness, so a resting bid is
filled exactly when the signal fires — adverse selection is far milder than for momentum.

So the re-test was legitimate. The answer is still no, and now it is quantified.

## Result

**The gross edge is REAL.** 15 of 18 configurations are gross-positive, gross PBO = 0.214,
best gross Sharpe **+1.29** (lookback 1h, hold 2h). This family was never a statistical
mirage — the ledger's "cost wall" diagnosis was exactly right.

**It is entirely consumed by cost.** Break-even round-turn cost, dense book: **0.46 bp**.

Turnover is the mechanism: 1.42x gross notional **per hour**.

## Sparse trading — the obvious escape, tested

Trading only extreme dislocations is the standard fix for a turnover-killed cross-sectional
book, so it got a full test: 72 variants across lookback x hold x threshold K x top-N.

It helps a lot, and still is not enough:

| variant | break-even cost (bp RT) |
|---|---|
| dense (trade everything, part 1) | 0.46 |
| **best sparse** (lb 1h, hold 4h, K=2.5σ) | **2.056** |
| achievable maker cost (HL, verified live) | **2.8** |

A 4.5x improvement in the break-even bar — and it still falls **36% short**.

**Verification on the full 72-config grid, net of maker cost:**

```
configs with POSITIVE net Sharpe        0 / 72
best config net Sharpe (annualised)     -0.271
deflated Sharpe on the best config      dsr = 0.0017   FAIL
```

The lone best cell is a corner, not a result: K=2.5 works only at lookback 1h; at lookback
4h the *same* threshold is strongly negative (−0.29, −0.25, −0.38 gross Sharpe). PBO reads
0.0 but that is uninformative here — a low PBO on a uniformly losing grid only means the
selection is consistently bad.

## Ledger update

| Cycle | Family | Old verdict | **New verdict** |
|---|---|---|---|
| c167, c168 | Crypto cross-sectional residual MR, hourly | reject — cost wall; *reopens with maker venue* | **PERMANENTLY CLOSED.** Reopening condition MET (maker venue + verified queue priority, 8.6→2.8 bp) and the family still fails by 1.4x. |

**The bar is now a number, not a condition.** Viability requires a round-turn all-in cost
below **2.06 bp** on a 15-name crypto perp cross-section. HL maker delivers 2.8 bp. No
venue offers sub-2 bp round-turn on this universe, and closing a 36% gap would require a
fee *rebate*, not a discount.

**Do not reopen on:** more lookbacks, more holds, different thresholds, different universe
size, or a new maker venue with comparable fees. All were tested or are covered by the
quantified bar. The only legitimate trigger left is an all-in round-turn cost below 2 bp —
i.e. a market-making rebate tier — at which point the strategy is a market-making business,
not a signal.

## Value of this result

This converts a standing "reopens if X" into "X happened, still dead, here is the number".
The entry cost the programme two prior cycles (c167/c168) plus a 2026-06 re-proof (c434d).
It should not cost a third.
