# Pre-registration — E8 gap book entry window (2026-08-04)

Written **before** any statistic is computed. Follows on from `EXIT_TIMING_PREREG_2026-08-04.md`.

## Standing constraint this must clear

`E8_GAPFADE_SPEC.md` (not included in this public copy) records a repo law: *"Params are round a-priori values — CPCV says do NOT
in-sample-tune them (PBO 10% over menu incl. ensembles)."* Re-sweeping a parameter for a
better number is exactly what that forbids. This study is admissible only because it is a
**mechanism test with a directional prediction registered in advance**, not a search:

The exit sweep found net bp/trade falls monotonically with hold length
(11:00 exit 0.80bp -> 12:00 1.32 -> 13:00 2.74 -> 14:00 4.52 -> 15:00 3.96 -> close 5.25).
Read literally, the book's P&L accrues roughly *linearly through the session* rather than in
an early impulse. The deployed book spends the first 60 minutes flat, only to measure the
opening ATR.

**Prediction P1:** if that reading is right, shortening the ATR window (entering earlier)
raises net bp/trade, *monotonically*, across the whole grid.

**Falsifier F1:** if bp/trade is flat, non-monotone, or falls as the window shortens, P1 is
wrong, the linear-accrual reading of the exit sweep is wrong, and the 60-minute window stands.
A single non-monotone step is enough to fail P1 — this is the guard against picking a lucky point.

## Design

Identical to the deployed book in every other respect (0.5 x ATR threshold, 2% stop,
session-close exit, next-bar fill, CME proxies mes/gc/cl, equal weight, `gauntlet` cost table).
Only the ATR/entry window varies:

`w in {15, 30, 45, 60, 90, 120}` minutes. ATR = mean bar range over the first `w` bars; entry
at the open of bar `w` (first bar after the window closes — causal by construction, same as live).
Grid is final. `w = 60` is the incumbent.

Note the confound, registered now: opening bars are the most volatile, so a shorter window
gives a *larger* mean bar range, hence a higher absolute entry threshold and fewer trades.
Trade count is therefore expected to fall as `w` falls. That joint effect is the honest one
to measure; no attempt will be made to hold trade count fixed.

## Kill rules

- **P1 first.** If P1 fails, stop. Report F1 and keep `w = 60`. No further checks are run,
  and no variant is called promotable regardless of its Sharpe.
- If P1 holds, the best `w` must then pass the same K1-K7 set as
  `EXIT_TIMING_PREREG_2026-08-04.md`, measured against `w = 60`:
  K1 Sharpe + OOS-median >= +0.15; K2 all four regime blocks positive; K3 leave-one-year-out
  >= 0.8x full; K4 leave-one-instrument-out >= incumbent's; K5 improves in >= 2 of 3 legs;
  K6 break-even cost >= 3x; K7 vol-normalised worst day not worse.
- **K10** No grid extension, no re-tuning after seeing results.

## What will NOT be done

No commits to `execution/`, no deploy, no touch of `execution/current_alpha_candidates.py`.
A pass here is a *proposal* requiring dry-run + paper validation before arming, per the
standing "never arm live blindly" rule.
