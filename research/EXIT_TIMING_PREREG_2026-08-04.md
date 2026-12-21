# Pre-registration — E8 gap book exit timing (2026-08-04)

Written **before** any statistic is computed. Kill rules below are binding.

## Motivation

The live E8 gap book (`execution/e8_gapfade_strategy.py`) has been swept on entry
threshold, stop width, leg set, and vol target. **Exit is the one structural dimension
never tested**: every trade is held to the RTH session close by construction, and no
cycle in the ledger (`research/ALPHA_ROADMAP_2026-07.md` Appendix A) tests an alternative.
`CLOSE_FINDINGS_2026-07-29.md` closed *close-auction alpha as a signal*; it did not test
*exit placement for an already-open gap trade*. Different question.

Two reasons this matters even if Sharpe is flat:

1. **DLL is the binding constraint on size, not Sharpe.** E8's 2.5% intraday
   limit caps the vol target at ~0.80%. An exit that cuts the book's worst-day excursion
   buys vol headroom, and annual EV rises with vol up to the knee (`E8_VOL_KNEE_2026-07-29.md` (not included in this public copy)).
2. Mechanism: overnight-gap information is fully impounded early in the session. Holding
   the remaining ~5h may be uncompensated exposure.

## Universe / data

CME 1m proxies as in `research/live_book_gauntlet_audit.py`: `mes` (SP leg, from 2023-01),
`gc` (XAU), `cl` (WTI). Data ends 2026-06. Costs from `gauntlet.COST_BP_RT`. This audits
the **signal**, not the CFD wrapper (unchanged limitation from the live-book audit).

## Variants (entry logic, 2% stop, next-bar fill all held IDENTICAL to live)

- **E0 baseline** — exit at RTH session close. This is the deployed book.
- **E1(m)** — profit target at `m x |gap|` in the trade's favour, measured from entry
  price; else session close. `m in {0.5, 1.0, 1.5}`. For a fade leg m=1.0 is
  approximately "gap fully closed".
- **E2(t)** — hard clock exit at `t in {11:00, 12:00, 13:00, 14:00, 15:00}` ET; else close.

Within a bar, if both stop and target are reachable, **the stop is assumed to fill first**
(conservative). Total variants tested = 8. `n_trials = 9` for the deflated-Sharpe check.

## Kill rules (all binding; a variant must pass ALL of K1-K7 to be called promotable)

- **K1** Full-sample net Sharpe > E0's, AND purged-fold OOS median Sharpe >= E0's + 0.15.
- **K2** Positive net Sharpe in every regime block (2022 / 2023 / 2024 / 2025-26).
- **K3** Leave-one-year-out: Sharpe with any single year removed >= 0.8 x full-sample.
- **K4** Leave-one-instrument-out: Sharpe with any single leg removed >= E0's own LOO minimum.
- **K5** Not one-leg-driven: net bp/trade improves vs E0 in >= 2 of 3 legs.
- **K6** Break-even cost multiple >= 3x real cost.
- **K7** Book worst-day drawdown (vol-normalised, both books scaled to equal daily vol)
  must not be worse than E0's. DLL is binding; a Sharpe win bought with fatter tails is rejected.

- **K8** The vol-headroom / annual-EV translation is computed ONLY for a variant that has
  already passed K1-K7. No EV number is quoted for a failed variant.
- **K9** If no variant passes, the recorded result is **"session-close exit stands"** and
  nothing is deployed. This is an expected and acceptable outcome.
- **K10** No in-sample re-tuning of `m` or `t` after seeing results. The grids above are final.
  If the best variant is at a grid edge, that is reported as-is, not extended.

## What will NOT be done

No commits to `execution/`, no deploy, no touch of `execution/current_alpha_candidates.py`
(editing it breaks liq strategy hashes / proof windows).
