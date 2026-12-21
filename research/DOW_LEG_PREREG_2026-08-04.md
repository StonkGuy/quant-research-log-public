# Pre-registration addendum — DOW gap-fade leg (2026-08-04)

Addendum to `NEW_LEG_PREREG_2026-08-04.md`. Written **before** any DOW-specific statistic
beyond the by-year scan already reported below.

## Disclosure of selection — read first

DOW (`mym`) was **not** in the original pre-registration. It was selected *after* seeing a
6-index by-year scan (`mnq`, `mym`, `m2k`, `mes`, `ftse`, `nkd`) run as a robustness check on
the incumbent. In that scan DOW was the only index positive in **every** year it covers:

| year | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| mym DOW Sharpe | +0.76 | +0.47 | +1.06 | +1.22 | +1.76 |
| mym DOW bp/trade | +4.3 | +1.5 | +3.4 | +6.7 | +6.7 |

This is **post-hoc selection from 6 candidates** and must be priced as such. The repo law
against in-sample tuning applies with full force.

## The consequence: year-consistency cannot be the pass criterion

DOW was chosen *because* its yearly record is uniformly positive. Re-using year-consistency
to promote it is circular and is therefore **forbidden here**. L2 and L3 from the parent
pre-registration are demoted to *reporting-only* for this leg — they will be printed but
they cannot contribute to a pass.

The leg may only be promoted on criteria **not used in its selection**:

- **D1 Cost.** Break-even cost multiple >= 3x real cost. (Not used in selection.)
- **D2 Diversification.** |rho| of daily P&L with the incumbent 3-leg book <= 0.60.
  Deliberately looser than the parent's 0.30: DOW is a US large-cap index and is *expected*
  to correlate with the SP leg. A leg that merely duplicates SP is not worth a slot, but the
  honest question for a same-family leg is whether it adds breadth, not whether it is exotic.
- **D3 Incremental, full-sample.** The 4-leg book's **full-sample net Sharpe** must exceed the
  3-leg book's on the identical overlapping window.
- **D4 Incremental, OOS.** The 4-leg book's purged-fold OOS median Sharpe must also exceed the
  3-leg book's on that window. **D3 and D4 must BOTH hold** — see the L6 defect below.
- **D5 Deflated.** Sharpe must survive the deflated-Sharpe haircut at `n_trials = 6`
  (the size of the scan DOW was picked from). This is the explicit price of the post-hoc pick.

- **D6** If DOW passes D1-D5, the result is a **proposal** requiring dry-run + paper validation
  before arming. No `execution/` change, no deploy, no sizing change.
- **D7** If it fails, record "3-leg book stands" and close the equity-index 4th-leg question
  for owned data.

## Defect found in the parent pre-registration's L6 — must not recur

The parent's **L6 used OOS *median-of-blocks* lift as a standalone promotion criterion. That
criterion is broken** and this run proved it empirically:

| cell | standalone Sharpe | book full-sample | book OOS median |
|---|---|---|---|
| NIKKEI_us_rth | +0.055 | 1.343 -> 1.145 (**worse**) | 1.096 -> 1.218 (**better**) |
| NSDQ_us_rth | −0.375 | 1.396 -> 1.133 (**worse**) | 0.840 -> 1.062 (**better**) |

Adding a near-zero or negative-edge leg roughly doubles trade density, which compresses the
dispersion of the 20 block Sharpes and drags the *median* up while the full-sample Sharpe
falls. Both failing cells posted a positive "OOS lift". Only the conjunctive L1 (standalone
Sharpe > 0.50) stopped a negative-edge leg from being called promotable.

**Rule going forward: block-median OOS lift is never a standalone criterion. It is only ever
conjunctive with a full-sample Sharpe improvement.** D3+D4 above encode this. The earlier
`EXIT_TIMING_PREREG` / `ENTRY_WINDOW_PREREG` K1 was already conjunctive and is unaffected.

## Separate finding recorded here — regime coverage of the live SP leg

`mes` history begins **2023-01**. The incumbent book's regime table shows "2022 bear +1.90",
but that block contains **only the `cl` and `gc` legs** — there is no equity leg in it at all.
The live SP gap-fade leg therefore has **zero pre-2023 evidence**, and its apparent
regime-robustness is inherited from oil and gold.

The one index with 2019-2022 coverage (`mnq`, Nasdaq) is negative in all four of those years
(−0.12 / −1.20 / −1.27 / −1.11). However the 2022 cross-section across five indices is
**mixed** (mym +4.3, ftse +3.6, m2k −0.5, nkd −1.6 bp/trade), so this is *not* evidence of a
post-2023 regime shift — consistent with `REVERSION_REGIME_FINDINGS_2026-07-29.md`, which
already rejected R1. The honest reading is narrower and still worth recording: **Nasdaq is a
poor fade instrument, and the SP leg's regime evidence is thinner than the book's regime
table makes it look.** This is a documentation/interpretation correction, not a kill signal,
and it triggers no change to live sizing.
