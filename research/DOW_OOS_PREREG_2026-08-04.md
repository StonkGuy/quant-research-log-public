# Pre-registration — DOW gap-fade, held-out confirmation (2026-08-04)

Written **before** the statistic is computed. Second addendum to
`NEW_LEG_PREREG_2026-08-04.md` / `DOW_LEG_PREREG_2026-08-04.md`.

## Why this test exists

DOW (`mym`, 2022-01 -> 2026-06) passed every promotion criterion it was eligible for
(D1 cost 5x, D2 rho +0.341, D3 book full-sample 1.343 -> 1.441, D4 book OOS median
1.096 -> 1.809) and failed **only D5**, the deflated-Sharpe haircut, purely because it was a
post-hoc pick from a 6-index scan:

| n_trials | 1 | 2 | 3 | 6 | 10 | 20 |
|---|---|---|---|---|---|---|
| DSR | **0.985 pass** | 0.947 | 0.897 | **0.785 fail** | 0.691 | 0.561 |

So the leg's entire disqualification is the price of how it was found, not a property of the
edge. That is precisely the situation a held-out confirmation resolves — and it is knife-edge
(passes at n_trials=1, fails at 2), so a weak confirmation must not be treated as a pass.

## The held-out data

`data/parquet/futures_cme/ohlcv__ym__1m_deep.parquet` covers **2015-01-01 -> 2024-12-30**
(YM, full-size Dow futures). The selection scan that produced DOW only ever saw `mym`, whose
history starts **2022-01-02**.

The window **2015-01-01 -> 2021-12-31** is therefore strictly prior to anything used in
selection: seven years, never inspected, on an instrument whose selection I could not have
been influenced by. The test is restricted to exactly that window. The 2022-2024 portion of
`ym__1m_deep` overlaps the selection window and is **excluded**.

## Design

Identical to the deployed book and to every prior cell: gap-FADE (declared a priori for
equity indices), 60-minute opening ATR, 0.5 x ATR threshold, 2% stop, next-bar causal fill,
RTH 09:30-16:00 ET session-close exit, `gauntlet.COST_BP_RT` costs. Nothing is re-tuned.

## Kill rules (binding)

- **H1** Net Sharpe over 2015-2021 > **+0.50**. Not merely > 0: DOW's in-selection Sharpe was
  +0.952, and a confirmation that limps in near zero does not rehabilitate a knife-edge DSR.
- **H2** Net bp/trade > 0 in **at least 5 of the 7** held-out years.
- **H3** Break-even cost multiple >= 3x on the held-out window alone.
- **H4** Deflated Sharpe on the held-out window at `n_trials = 1` must pass. n_trials=1 is
  correct **here and only here**: this window was fixed by the calendar before any statistic
  was seen, and exactly one configuration is being tested on it.

- **H5** If H1-H4 all hold, DOW is confirmed out-of-sample and becomes a **proposal** for the
  4th leg — still requiring dry-run + paper validation before arming. No `execution/` change
  is made in this session regardless of outcome.
- **H6** If any of H1-H4 fails, DOW is **closed**, the 2022-2026 record is recorded as
  selection luck, and the equity-index 4th-leg question is closed for owned data.
- **H7** No window extension, no re-tuning, no direction flip, no "but it works if I also
  include 2022" after seeing results. The window and the grid are final.

## Known limitation

`ym` (full-size) and `mym` (micro) are different contracts on the same underlying index. They
are not independent instruments — this is a held-out **time** test, not a held-out instrument
test. It cannot rule out that Dow gap-fade is real but E8's DOW.C CFD wrapper prices it away;
that remains the standing proxy limitation the whole book carries.
