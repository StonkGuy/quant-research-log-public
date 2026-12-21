# Findings — WTI leg re-test: RETAINED, 3-leg book stands (2026-08-04)

Pre-registration: `WTI_LEG_PREREG_2026-08-04.md`. No `execution/` file modified, nothing deployed.

## Verdict

**W6 applies: the 3-leg book stands unchanged.** Three of four conjunctive kill rules fail.

| rule | requirement | measured | verdict |
|---|---|---|---|
| W1 magnitude | 2-leg Sharpe − 3-leg >= +0.30 | **+0.068** (1.738 vs 1.670) | **FAIL** |
| W2 significance | paired bootstrap p < 0.05 | p = 0.034 | pass |
| W3 leg is dead | WTI Sharpe < 0.50 **and** OOS median < 0.30 | +0.252 and **+0.517** | **FAIL** |
| W4 not one bad year | 2-leg wins >= 3 of 4 years | **2 of 4** (2023, 2026-partial) | **FAIL** |

Window 2023-01-02 -> 2026-06-05, deployed equal-risk weighting. WTI standalone on that window:
Sharpe +0.252, +2.14 bp/trade over 848 trades — weak, but alive and positive. The 3-leg book's
purged-block OOS median is *higher* than the 2-leg's (**2.485** vs 2.028).

## The trap this run walked into and out of

The intermediate number that triggered the whole test was **equal-notional**:

| book | 2023+ Sharpe | 2023+ OOS median |
|---|---|---|
| 3-leg, equal-notional | 1.184 | 0.862 |
| 2-leg, equal-notional | **1.956** | **1.755** |
| 3-leg, deployed weights | 1.670 | **2.485** |
| 2-leg, deployed weights | 1.738 | 2.028 |

A 0.77 Sharpe gap collapsed to 0.068 once the deployed weighting was used, and the OOS-median
ordering **reversed**. WTI carries ~20% of book risk live (vol-normalized, `risk_weight` 0.5);
equal-notional silently gives it a third. The pre-registration's requirement to reproduce the
deployed weighting in the deciding run is the only thing that stopped a live leg being cut on a
weighting artifact.

Generalization worth carrying: **any comparison that motivates a live change must be run at
deployed weights before it is believed, not after.** Same family of error as the block-median
defect recorded in `DOW_LEG_PREREG_2026-08-04.md` — a statistic that is not the one governing live
capital.

## The real defect, which stands regardless

The re-test was justified. `mes` starts 2023-01-02, so the **2022 block contains zero SP trades**
(246 `gc` + 246 `cl` only). The spec's claim that WTI *"FIXES the lone soft year (2022 −0.46 ->
+0.82)"* describes WTI rescuing **gold's** bad 2022 — the 2-leg-vs-3-leg comparison that admitted
WTI ran on a window where the incumbent's largest leg was absent for the first 20% of the sample.
The conclusion survives re-testing on the correct window; the original justification did not
establish it. `E8_GAPFADE_SPEC.md` (not included in this public copy) now carries this correction.

Also standing: WTI's 2022 (+22.55 bp/trade) is a 4x outlier against its own other years
(−5.48 / +2.48 / +11.88 / −4.17). The leg is retained as a genuine-but-modest diversifier, not as
the strong standalone the +0.72 full-sample Sharpe suggests. That full-sample figure is
2022-inflated and should not be quoted as forward expectation.

## Open, unchanged

No held-out window exists for `cl` (local parquet starts 2022-01-02, no `cl__1m_deep`). Deep
`es`/`gc`/`cl` history from Databento remains the single cheapest way to resolve both this and the
SP leg's missing pre-2023 evidence. **Blocked: no `DATABENTO_API_KEY` on the box.**
