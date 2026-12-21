# Sizing-Basis Audit — does the 2026-07-13 correction deliver target vol?

**Date:** 2026-07-29
**Scripts:** `research/sizing_basis_audit.py`, `research/sizing_basis_audit2.py`
**Raw:** `results/live_audit/sizing_basis_audit*.json`
**Window:** 2023-01-04 → 2026-06-05, 770 sessions where all three legs have data.

⚠️ Uses CME futures (mes/gc/cl) as a proxy for the CFDs actually traded. The runner's vol
input comes from the **venue**, so the pinned fractions below are indicative, not exact.

---

## Context — the defect was already fixed; this checks the fix

The book once realised ~1/3 of design vol. Two causes were corrected on 2026-07-13:

```python
BOOK_L1_STD     = 0.4791                              # linear leg budgets -> book vol
STRAT_C2C_RATIO = {"SP":1.10, "XAU":0.66, "WTI":0.54} # c2c vol -> strategy-return vol
MAX_LEG_STOP_BUDGET = 0.012                           # "sizing rail; non-binding backstop"
```

The code claims: *"realized book vol == TARGET_DAILY_VOL x cushion **by construction**."*
Verified against the runner (`e8_gapfade_runner.py:444`, `_recent_leg_daily_vol` =
`ret.tail(20).std()`), the modelled sizing chain matches the deployed one exactly.

## Finding 1 — the rail is NOT a "non-binding backstop". It binds ~87% of the time.

`MAX_LEG_STOP_BUDGET / stop_frac = 0.012 / 0.02 = 0.600x` account notional.

| leg | median target notional | **% sessions pinned** | median size vs intended |
|---|---|---|---|
| SP | 0.819x | **86.3%** | 73% |
| XAU | 1.048x | **87.9%** | **57%** |
| WTI | 0.325x | 0.6% | 100% |

Two of three legs are capped on ~7 sessions in 8, XAU at little over half its intended
size. The code comment describing this as non-binding is wrong on this data.

## Finding 2 — BOOK_L1_STD does not reproduce

| derivation | value | implied book vol |
|---|---|---|
| deployed | 0.4791 | 1.000x target |
| re-derived, common window (770 sessions) | **0.5870** | 1.225x target |
| re-derived, union index with zero-fill | 0.5352 | 1.117x target |

Neither derivation lands on 0.4791. The definition used (`sum of legs/leg_std x w/2.5`)
matches the code comment, so the gap is likely a difference in which sessions are counted
(zero-fill / calendar padding). **This is a flag to re-verify, not a claim that it is
wrong** — I cannot see the script that produced it.

## Finding 3 (the important one) — the book hits target by CANCELLATION, not construction

The two errors point in opposite directions and nearly offset:

```
target                            0.800%
realised, rail NOT applied        0.980%   (1.225x)  <- BOOK_L1_STD too low, oversizes
realised, rail APPLIED            0.851%   (1.064x)  <- rail cuts 13.1% back off
```

So the book does land near its target — but **because a too-low `BOOK_L1_STD` oversizes by
~22% and a rail that was believed non-binding cuts ~13% back**, not because the bases are
right. The claim "by construction" does not hold; it is a coincidence of two offsetting
errors.

**Why that is fragile:** the cancellation depends on how often the rail binds, which is a
function of the vol regime (the rail binds when trailing vol is *low*). In a higher-vol
regime the rail stops binding and the book drifts toward **1.2x target** — an unrequested
sizing increase, arriving silently, with no code change.

The leg mix, at least, is healthy: variance share **SP 47.3% / XAU 37.6% / WTI 15.1%**,
against the validated ~44% SP. The SP-heavy tilt (~73%) that the correction targeted is
genuinely fixed.

## Finding 4 — realised vol sits above the DLL-touching threshold

`E8_VOL_KNEE_2026-07-29.md` (not included in this public copy) §3b: the worst day in the 1,164-day sample (−3.478σ) alone
breaches the fixed 2.5% DLL at **0.719%** book vol. The composed realised vol here is
**0.851%** (and 0.980% without the rail). Both are above that line — at 0.851% that day
would be a −2.96% hit.

This does **not** mean a bust is likely: the deployed **DLL breaker**
(per an internal note) de-risks before a hard breach, and convex cushion sizing
cuts size in drawdown. Neither is modelled here. But it does mean the breaker is
**load-bearing at current sizing**, rather than the backstop-of-last-resort it reads as.

## Recommended actions (numbers first, no change made)

1. **Re-verify `BOOK_L1_STD`** against whatever script produced 0.4791, and record the
   session set used. If 0.587 is right, the book is oversized ~22% before the rail.
2. **Decide the rail's role explicitly.** It is currently doing 13% of the vol targeting
   while documented as inert. Either raise `MAX_LEG_STOP_BUDGET` so it is genuinely a
   backstop and let `BOOK_L1_STD` control size, or keep it and document it as an active
   sizing constraint. The present state — an active constraint labelled inert — is how the
   *next* silent vol drift gets missed.
3. **Re-measure `STRAT_C2C_RATIO`.** Deployed values came from **32 venue sessions** to
   2026-07-13; ~11 more sessions exist now. A parquet cross-check over 828–1,109 sessions
   gives SP 0.73 / XAU 0.46 / WTI 0.58 vs deployed 1.10 / 0.66 / 0.54 — same direction for
   XAU and WTI, but **SP disagrees by ~1.5x**. Futures are not CFDs so a gap is expected;
   a 1.5x gap on a 32-session estimate is worth re-measuring on the venue.
4. **Treat the DLL breaker as load-bearing** in any future sizing work (Finding 4).

None of this argues the book is mis-sized *today* — realised 1.064x target is close. It
argues the mechanism keeping it there is not the one documented.
