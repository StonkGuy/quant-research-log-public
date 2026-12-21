# Findings — exit timing and entry window: incumbent stands on both (2026-08-04)

Pre-registrations: `EXIT_TIMING_PREREG_2026-08-04.md`, `ENTRY_WINDOW_PREREG_2026-08-04.md`.
Results: `results/exit_timing/sweep.json`, `results/exit_timing/entry_window.json`.
No `execution/` change, nothing deployed.

## 1. Exit timing — K9 applies, session-close exit stands

Nine variants: E0 the deployed session-close exit, E1 profit targets at m x |gap|, E2 clock exits.

| variant | n | Sharpe | OOS median | bp/trade | LOO-year min | LOO-inst min | BE cost | worst day |
|---|---|---|---|---|---|---|---|---|
| **E0 close (deployed)** | 3040 | **1.343** | 1.096 | **5.25** | **1.11** | **1.037** | **5x** | −1.57% |
| E1 m=0.5 | 3040 | 0.811 | 0.589 | 1.85 | 0.62 | 0.626 | 3x | −2.51% |
| E1 m=1.0 | 3040 | 0.981 | **1.314** | 2.76 | 0.89 | 0.675 | 3x | −2.04% |
| E1 m=1.5 | 3040 | 1.182 | 0.980 | 3.86 | 1.04 | 0.889 | 4x | −1.76% |
| E2 11:00 | 3040 | 0.520 | 0.003 | 0.80 | 0.23 | 0.278 | 2x | −2.90% |
| E2 12:00 | 3040 | 0.542 | 0.101 | 1.32 | 0.31 | 0.193 | 2x | −2.21% |
| E2 13:00 | 3040 | 0.941 | 0.697 | 2.74 | 0.74 | 0.662 | 3x | −1.97% |
| E2 14:00 | 3040 | 1.310 | 1.041 | 4.52 | 1.11 | 0.971 | 4x | −1.78% |
| E2 15:00 | 3040 | 1.125 | 1.027 | 3.96 | 0.85 | 0.749 | 4x | −1.75% |

**E0 is best or tied-best on every column** — Sharpe, bp/trade, both leave-one-out minima,
break-even cost multiple, and worst vol-normalised day. No variant passes K1. The nearest, E2 14:00,
is worse on the full sample (1.310 vs 1.343) while adding a hard clock the incumbent doesn't need.

The result also has a clean mechanical reading: cutting the hold short (E2 11:00/12:00, E1 m=0.5)
destroys most of the edge, and the monotone recovery toward the close says the gap-reversion move
keeps paying right up to the session end. The intraday-FLAT constraint and the profit-maximising
exit happen to coincide, which is a convenient place to be.

## 2. Entry window — P1 does not hold, the a-priori 60-minute opening ATR stands

| ATR window | n | Sharpe | OOS median | bp/trade | LOO-year min | BE cost |
|---|---|---|---|---|---|---|
| 15 min | 3033 | 0.940 | 0.880 | 3.67 | 0.60 | 4x |
| 30 min | 3039 | 0.865 | 0.958 | 3.23 | 0.51 | 3x |
| 45 min | 3037 | 1.031 | **1.163** | 4.14 | 0.76 | 4x |
| **60 min (deployed)** | 3040 | **1.343** | 1.096 | **5.25** | **1.11** | **5x** |
| 90 min | 3042 | 0.753 | 0.986 | 2.82 | 0.35 | 3x |
| 120 min | 3046 | 0.738 | 0.515 | 2.43 | 0.42 | 3x |

`P1_holds: false`. The deployed 60-minute window is the best full-sample value on a grid it was
never tuned on, which is reassuring — but the honest reading is narrower than "60 is the peak":

- Full-sample Sharpe is sharply peaked at 60 (45 -> 1.031, 90 -> 0.753), which is *too* sharp for a
  parameter that should behave smoothly. That sharpness is mostly full-sample noise.
- The OOS medians are much flatter (0.880 / 0.958 / **1.163** / 1.096 / 0.986 / 0.515) and actually
  peak at **45**, not 60.

Taken together the defensible statement is a **plateau across 45-60 minutes**, with 15/30 too short
(not enough bars to estimate an opening ATR) and 90/120 too long (the entry misses the reversion).
There is no evidence to move off 60, and per K10/P-rules no re-tuning is permitted on this grid
anyway. Recorded so nobody reads the peak as stronger than it is.

## 3. Third independent instance of the median-vs-full-sample divergence

E1 m=1.0 posts the **highest OOS median in the whole exit sweep (1.314, above E0's 1.096)** while
being far worse on the full sample (0.981 vs 1.343) and worse on every robustness column. Had K1
been written as "OOS median lift" alone, it would have promoted a variant that costs 0.36 Sharpe.

Same pattern as the NIKKEI and NSDQ cells in `NEW_LEG_FINDINGS_2026-08-04.md` §3. K1 was already
conjunctive and caught it. Three independent occurrences in one session is enough to treat this as
a property of the metric rather than a coincidence: **block-median OOS lift is not a promotion
criterion on its own** — see `DOW_LEG_PREREG_2026-08-04.md` for the mechanism (density compresses
block dispersion and drags the median up).

## Consequence

Exit timing, entry window, and the 4th-leg question are all now closed for owned data. The gap book
is unchanged: SP.C fade / XAUUSD.C continue / WTI.C fade, 60-minute opening ATR, 0.5x threshold,
2% stop, session-close exit.
