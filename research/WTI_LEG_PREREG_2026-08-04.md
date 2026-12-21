# Pre-registration — is the deployed WTI leg carried by 2022 alone? (2026-08-04)

Written **before** the deciding statistic is computed. Unlike `NEW_LEG_PREREG` this concerns a
**leg already live in a funded-track book**, so the burden of proof runs the other way: the
incumbent stays unless the evidence against it is strong.

## Disclosure of how this was found — read first

Not from a hypothesis. While correcting the regime table in `E8_GAPFADE_SPEC.md` (not included in this public copy) (see
`NEW_LEG_FINDINGS_2026-08-04.md` §5), a per-leg by-year table was printed and showed:

| leg | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| SP (`mes`) | **no data** | +6.19 | +0.72 | +11.78 | +5.98 |
| XAU (`gc`) | −1.46 | +4.12 | +4.09 | +1.24 | +13.64 |
| WTI (`cl`) | **+22.55** | −5.48 | +2.48 | +11.88 | −4.17 |

(net bp/trade, real costs). WTI's 2022 is a 4x outlier against its own other years.

This matters because of a **methodological defect in the leg's original admission**. The spec
justifies WTI with: *"3-leg book DOMINATES the 2-leg on every OOS metric ... and it FIXES the
lone soft year (2022 −0.46 -> +0.82)"*. But `mes` starts 2023-01-02 — **the 2022 block contains
zero SP trades** (verified: 2022 book = 246 `gc` + 246 `cl`, 0 `mes`). So the "soft year WTI
fixed" was a gold-only year, and the 2-leg-vs-3-leg comparison that admitted WTI was run on a
window where the incumbent's largest leg was absent for the first 20% of the sample.

The defect is real and independent of the outcome of this test. What is *not* yet established is
whether it changes the answer.

## Unweighted numbers already seen (full disclosure)

Equal-notional, not the deployed weighting — these motivated the test and **cannot** count as its
result:

| book | window | Sharpe | OOS median |
|---|---|---|---|
| 3-leg | full | +1.352 | +0.692 |
| 3-leg | 2023+ | +1.184 | +0.862 |
| 2-leg | full | +1.582 | +1.317 |
| 2-leg | 2023+ | +1.956 | +1.755 |
| WTI standalone | 2023+ | +0.234 | −0.102 |

## What is actually being tested

The deployed book is **equal-RISK**, not equal-notional: each leg's return is divided by its own
vol (`STRAT_C2C_RATIO` SP 1.10 / XAU 0.66 / WTI 0.54) and then multiplied by `risk_weight`
(SP 1.0, XAU 1.0, **WTI 0.5**). WTI is already only ~20% of book risk. The numbers above overweight
it. The deciding run must reproduce the deployed weighting.

Window: **2023-01-02 -> 2026-06-05**, the only period on which all three legs exist. This window is
forced by data availability, not chosen after seeing a result — it is the sole apples-to-apples
comparison, and its absence is exactly the original defect.

## Kill rules (binding, declared before the weighted run)

The leg is **retained by default**. To act against it, ALL of the following must hold:

- **W1 Magnitude.** Under deployed weights on the common window, the 2-leg book's net Sharpe must
  exceed the 3-leg book's by **>= 0.30**. A smaller gap is not worth a live change.
- **W2 Significance.** Paired daily P&L difference (2-leg minus 3-leg), stationary block-bootstrap
  (10-day blocks, 2000 resamples): mean > 0 at **p < 0.05**.
- **W3 The leg itself is dead, not merely quiet.** WTI standalone on the common window must show
  Sharpe **< 0.50** AND purged-block OOS median **< 0.30**.
- **W4 Not one bad year.** The 2-leg book must beat the 3-leg book in **at least 3 of the 4**
  calendar years 2023 / 2024 / 2025 / 2026-partial.

- **W5 Outcome mapping.** If W1-W4 all hold and WTI's standalone Sharpe on the window is **>= 0**,
  the recommendation is **downweight** (risk_weight 0.5 -> 0.25), not deletion: a positive-but-weak
  diversifier is worth less, not nothing. Deletion is recommended only if standalone Sharpe < 0.
- **W6** If any of W1-W4 fails, **the 3-leg book stands unchanged**, and the finding is recorded as
  a documentation correction to the spec's regime table only.
- **W7** No re-tuning of `GAP_ATR_THRESHOLD`, `STOP_FRAC`, the ATR window, or the mechanism
  direction. No window extension. No substituting BRENT for WTI after seeing results — Brent is a
  near-duplicate underlying and would be a fresh post-hoc pick, not a confirmation.
- **W8** Any change that passes is a **proposal**: config change proposed, dry-run + forward
  monitoring before it governs live orders. The E8 gap book is on a funded track; a leg-weight
  change is a live-capital change and gets the same treatment as arming.

## Known limitation

There is no held-out window for `cl` — the local parquet starts 2022-01-02 and no
`cl__1m_deep` exists (Databento purchase is blocked: no `DATABENTO_API_KEY` on the box). So unlike
the DOW kill, this cannot be settled by out-of-sample confirmation. That asymmetry is deliberately
priced into the kill rules: four conjunctive hurdles, an incumbent-favouring default, and a
downweight-not-delete outcome.
