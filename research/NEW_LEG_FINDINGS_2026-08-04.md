# Findings — E8 instrument universe, new legs, and a regime caution on the live book (2026-08-04)

Pre-registrations: `NEW_LEG_PREREG_2026-08-04.md`, `DOW_LEG_PREREG_2026-08-04.md`,
`DOW_OOS_PREREG_2026-08-04.md`. Results: `results/new_leg/*.json`,
`results/e8_instruments.json`. Nothing was deployed; no `execution/` file was modified.

---

## 1. The E8 instrument universe is now ground truth, not folklore

No instrument dump existed anywhere in the repo. `execution/e8_multistrat_signals.py` carried
a hand-maintained 34-symbol list, and two roadmap tiers rested on beliefs about that list that
had **no in-repo source**.

`results/e8_instruments.json` — pulled 2026-08-04 via `TradeLockerAdapter.list_instruments()`,
read-only, no order path touched — is the real universe: **46 instruments**, 28 FOREX,
10 "EQUITY_CFD" (indices + metals + oils), 8 CRYPTO.

Ledger corrections:

| claim in ledger | verdict |
|---|---|
| Tier 2.2 "E8 doesn't list NG" | **CORRECT.** No NG. That dead end is now closed *with a source*. |
| Tier 2.3 "FTSE isn't on E8" | **CORRECT.** No FTSE. |
| Tier 2.3 DAX blocked | **CORRECT**, but for the other reason: DAX.C *is* listed; `fdax` starts 2025-03, so it is data-blocked, not wrapper-blocked. |
| Tier 2.3 Nikkei blocked on short history | **WRONG.** NIKKEI.C is listed and `nkd` covers 2022-01 -> 2026-06. |
| 4th-leg search "exhaustively closed" | **INCOMPLETE.** NSDQ.C and ASX.C were never considered at all. |

Also newly visible: **8 crypto CFDs** (BTC/ETH/SOL/XRP/ADA/BNB/BCH/LTC) on the E8 wrapper —
an entire asset class the gap book never touched. Not pursued here: E8 crypto costs are
10-50x the index legs, and 24/7 instruments have no session gap to fade, so the gap mechanism
does not apply. Recorded for completeness, not as a lead.

## 2. New legs tested — all rejected

Direction declared gap-FADE a priori for every equity index (roadmap mechanism map); never
flipped after the fact. Incumbent 3-leg book reproduced exactly at Sharpe **1.343** /
OOS median **1.096**, matching the 2026-07-29 live-book audit, which validates the harness.

| cell | n | Sharpe | bp/trade | rho vs book | verdict |
|---|---|---|---|---|---|
| NIKKEI us-RTH | 1118 | +0.055 | +0.23 | +0.330 | reject (L1-L5 fail) |
| NIKKEI Tokyo-RTH | 1119 | −0.195 | −0.74 | −0.031 | reject |
| NSDQ us-RTH (control) | 1681 | −0.375 | −2.23 | +0.236 | reject |
| DOW (post-hoc pick) | 1070 | +0.952 | +4.28 | +0.341 | reject on D5, then **closed** by held-out test |

**Verdict: 3-leg book stands.** The equity-index 4th-leg question is now closed for owned data.

## 3. A defect in my own criterion — block-median OOS lift is not a promotion test

Both failing cells posted a *positive* "OOS median lift" while making the book **worse**:

| cell | standalone Sharpe | book full-sample | book OOS median |
|---|---|---|---|
| NIKKEI us-RTH | +0.055 | 1.343 -> 1.145 (worse) | 1.096 -> 1.218 (better) |
| NSDQ us-RTH | −0.375 | 1.396 -> 1.133 (worse) | 0.840 -> 1.062 (better) |

Adding a near-zero-edge leg roughly doubles trade density, compressing the dispersion of the
20 block Sharpes and dragging the *median* up while full-sample Sharpe falls. Only the
conjunctive standalone-Sharpe rule stopped a negative-edge leg being called promotable.

**Standing rule: block-median OOS lift is never a standalone criterion — only ever conjunctive
with a full-sample Sharpe improvement.** The earlier `EXIT_TIMING` / `ENTRY_WINDOW` K1 was
already conjunctive and is unaffected.

## 4. DOW: how a good-looking leg was killed properly

DOW was picked *after* seeing a 6-index by-year scan — the only index positive in every year
it covered. It then passed everything it was eligible for: cost 5x, rho +0.341, book
full-sample 1.343 -> **1.441**, book OOS median 1.096 -> **1.809**. It failed only the
deflated-Sharpe haircut, and only because of how it was found:

| n_trials | 1 | 2 | 3 | 6 | 10 | 20 |
|---|---|---|---|---|---|---|
| DSR | 0.985 **pass** | 0.947 | 0.897 | 0.785 **fail** | 0.691 | 0.561 |

Rather than argue the haircut, it was tested on data that could not have influenced its
selection: `ohlcv__ym__1m_deep.parquet`, window **2015-01-01 -> 2021-12-31** (the selection
scan only ever saw `mym`, which starts 2022-01).

**Held-out result: Sharpe −0.116, bp/trade −0.49, 4/7 years positive, break-even cost 1x,
DSR 0.378. All four kill rules fail. DOW is closed.**

A leg that would have added +0.098 full-sample and +0.713 OOS-median book Sharpe was stopped
before reaching a funded account. This is the pre-registration doing its job.

## 5. ⚠️ The finding that matters for live capital

DOW gap-fade, **same instrument, same params, same mechanism**:

| window | Sharpe | bp/trade |
|---|---|---|
| 2015-2021 (`ym` deep) | **−0.116** | −0.49 |
| 2022-2026 (`mym`) | **+0.952** | +4.28 |

Corroborated on the only other index with pre-2022 coverage — Nasdaq (`mnq`) is negative in
**every** year 2019-2022 (−0.12 / −1.20 / −1.27 / −1.11) and turns mixed-positive from 2023.

So US equity-index gap-fade appears to **switch on around 2022**. The live book's SP leg
(`mes`) has data only from **2023-01** — it sits entirely inside the favourable window.

Two things must be said precisely, because it is easy to overstate this:

- The book's regime table reads "2022 bear +1.90", which looks like out-of-regime evidence for
  the whole book. It is not: `mes` starts 2023, so **that block contains only the `cl` and `gc`
  legs**. The SP leg has *zero* pre-2023 evidence, and its apparent regime robustness is
  inherited from oil and gold. This is an interpretation correction to how the existing table
  should be read.
- This is **not** a re-litigation of the post-2023 reversion-regime question.
  `REVERSION_REGIME_FINDINGS_2026-07-29.md` rejected R1, and the 2022 cross-section here is
  genuinely mixed (mym +4.3, ftse +3.6, m2k −0.5, nkd −1.6 bp/trade). The narrow, defensible
  claim is about **gap-fade specifically on US equity indices**, where a within-instrument
  break is visible in Dow.

Neither `cl` nor `gc` has pre-2022 data in the repo, so the same test cannot be run on the
oil and gold legs. Their pre-2022 behaviour is simply unknown.

### What was deliberately NOT done

No change to live sizing, leg weights, or the SP leg. One proxy study is not grounds for
re-weighting funded capital, and the deployed book already carries the Tier 1.1 forward
tripwire (20-day realised Sharpe < 0, or any single day breaching −2.25% => halt and
re-validate).

### Recommended, in priority order

1. **Read the book's regime evidence correctly.** The SP leg is a post-2023-only leg. Update
   the regime table's interpretation in `E8_GAPFADE_SPEC.md` (not included in this public copy) so nobody re-derives false
   comfort from the "2022 bear" block.
2. **Buy deep history for `es`/`gc`/`cl`** (Databento, the `ym__1m_deep` precedent, ~tens of
   dollars). This is the single cheapest way to convert the largest open question about the
   live book — is any leg's edge pre-2022? — from unknown to measured. Currently the entire
   book rests on 2022-2026 and the SP leg on 2023-2026.
3. **Weight the forward tripwire toward the SP leg specifically**, since it is the leg with
   the least out-of-regime support.
