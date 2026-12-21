# Findings — FX weekend-gap: no edge, CLOSED (2026-08-04)

Pre-registration: `FX_WEEKEND_GAP_PREREG_2026-08-04.md`. Code: `research/fx_weekend_gap.py`.
No `execution/` change, nothing deployed.

## Why it was worth testing

`E8_GAPFADE_SPEC.md` (not included in this public copy) dismisses "bonds/FX/ags (no real cash gap, not E8-tradeable)". For FX both
halves were wrong: E8 lists **28 FOREX instruments** — its largest and **cheapest** class
(~0.5 bp RT vs 1.2/1.5/2.4 for SP/XAU/WTI) — and they map **1:1** onto 28 local daily parquets with
**19 years** of history. FX has no daily gap but it does have a **weekend** gap: Friday ~22:00 UTC
close to Sunday ~22:00 UTC reopen, all weekend news priced into the thinnest liquidity of the week.
Verified before testing that the daily bars are Mon-Fri only, so Monday-open vs Friday-close is a
genuine gap and not a stitched continuation.

## Verdict: CLOSED (F9). Three of the first three kill rules fail.

| rule | requirement | measured | verdict |
|---|---|---|---|
| F1 | pooled net Sharpe > +0.50 | **−0.543** | **FAIL** |
| F2 | break-even cost >= 3x real 0.5 bp | **0.0x** (gross +0.02 bp/trade) | **FAIL** |
| F3 | >= 13 of 19 years net-positive | **2 of 19** | **FAIL** |

Stage 1: 28 pairs, 2007-01 -> 2026-06, **11,358 signals** over 911 weeks, threshold 0.5x lagged
20-day ATR, entry Monday open, exit Monday close, 2.0 bp cost (4x E8's real FX cost).

**The gross number is the whole result: +0.019 bp/trade, t = 0.08.** Not "small after costs" —
there is no gross move to capture. The fade-vs-continue artifact test confirms it from the other
side: CONTINUE scores −2.02 bp/trade against FADE's −1.98, i.e. **both directions simply pay the
cost**, which is exactly what a zero-mean gap looks like.

## The test had unusually high power, which makes the zero meaningful

Pooling ~25 pairs per week collapses the weekly cross-sectional standard deviation to ~1-3 bp while
the cost is paid with near-certainty. In the later blocks the weekly std is ~1 bp against a
deterministic ~2 bp cost, which is why block Sharpes run to −10 or worse. The flip side: **a gross
edge of even 1 bp/trade would have produced a pooled Sharpe near +7.** Nothing of the sort is
present. This is a well-powered zero, not an underpowered shrug.

## Stage 2 disagreed, and the disagreement is explained

The causal hourly confirmation (7 majors, 2023-09 -> 2026-06, enter 2 bars after the Monday 00:00
open, 2% stop, exit 21:00) fired **87 trades over 30 weeks** at **+23.62 bp/trade**, Sharpe +0.995 —
opposite in sign to stage 1 over the same calendar years (−1.90 / −1.39 / −1.59 / −2.54 bp/trade).

Cause: measuring the gap from Monday 00:00 UTC means most of the reopen move is already absorbed,
so the 0.5x ATR filter only fires on **extreme** weekends. Stage 2 was silently sampling the largest
gap decile. Checking that subset on the full 19-year sample settles it — gross bp/trade by
|gap|/ATR bucket:

| bucket | n | gross bp | std bp | t |
|---|---|---|---|---|
| 0.50-0.75 | 4337 | −0.09 | 27.1 | −0.21 |
| 0.75-1.00 | 2742 | +0.39 | 17.7 | +1.16 |
| 1.00-1.50 | 2780 | −0.53 | 24.5 | −1.14 |
| 1.50-2.00 | 930 | −0.19 | 13.2 | −0.43 |
| 2.00-3.00 | 368 | −0.88 | 13.7 | −1.24 |
| **> 3.00** | **201** | **+7.39** | **97.9** | **+1.07** |

The extreme bucket is the only positive one, at **t = 1.07 over 19 years** with a standard
deviation 13x its mean. Stage 2's 87 trades are 87 draws from that bucket. Noise, fully accounted
for.

Per **F10** this cannot be retreated into an "extreme weekend gaps only" strategy: that subset was
identified after seeing results, it is not significant on the full sample, and at ~11 trades/year
across all 28 pairs it would not be a tradeable leg even if it were.

## What the spec's dismissal should have said

"No real cash gap, not E8-tradeable" was wrong on both counts for FX. The correct reason to exclude
FX is now measured: **the FX weekend gap is unbiased.** It is a real, large, frequently-occurring
gap that simply does not mean-revert or continue on average — over 11,358 observations and 19 years,
its conditional drift is statistically indistinguishable from zero. Bonds and ags remain excluded
for the original reason (not on E8) and that is now sourced by `results/e8_instruments.json`.

## Consequence for the 4th-leg question

With FX measured and closed, every one of E8's 46 instruments is accounted for:

- **deployed (3):** SP.C, XAUUSD.C, WTI.C
- **tested and rejected (3):** NSDQ.C, NIKKEI.C, DOW.C
- **measured and closed (28):** all FOREX — this document
- **mechanism inapplicable (8):** crypto CFDs, 24/7, no session gap, 10-50x cost
- **data-blocked (4):** DAX.C (`fdax` starts 2025-03), ASX.C and BRENT.C (no local data),
  XAGUSD.C (`si` has a **median of 4 RTH bars/day**, so the 60-minute opening ATR cannot be
  computed — the spec's "too sparse" was right, and understated)

**The 4th-leg search is now closed across the entire E8-tradeable universe for owned data.** Not by
assertion this time, by enumeration. The remaining way to reopen it is buying data for DAX/ASX/BRENT
— and that is a lower priority than buying deep `es`/`gc`/`cl` history, which addresses the live
book's actual open question (`NEW_LEG_FINDINGS_2026-08-04.md` §5). Both are blocked on
`DATABENTO_API_KEY`.
