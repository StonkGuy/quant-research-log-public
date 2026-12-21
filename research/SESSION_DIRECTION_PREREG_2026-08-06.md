# Pre-registration — daily-horizon direction, executed session-flat, on E8's cheap indices

Written 2026-08-06 before any return in this family was computed.

## Why this cell is open when the neighbouring ones are closed

Two E8 families are closed on measurement, and both closed for a *cost* reason that does
not apply here:

- `e8-intraday-family-closed-on-cost` — 5m reversion/momentum shapes produce **0.2–1.5bp
  gross per trade** against a 0.7–2.4bp round turn. The edge and the cost floor are the
  same size, so nothing survives.
- `e8-gapfade-family-closed` — the overnight gap signal itself decayed to zero; the
  execution was never the problem.

The untested cell is **daily-horizon direction held for one session and flat overnight**:

| | gross per trade | round turn | margin |
|---|---|---|---|
| 5m shapes (closed) | ~1bp | 0.7–2.4bp | ~1x — hopeless |
| session open→close | ~60bp (a session's move) | 0.7–1.3bp | **~45–85x** |

Swap is zero by construction (flat overnight), which is the other cost that killed the
multi-night book (`E8_REAL_COSTS.md` (not included in this public copy): ~0.9bp/night, 3.5–12x the validated EV). So in this
cell **cost is not the binding constraint — signal quality is the only question.** That is
the opposite of every previous E8 search and is the entire reason to run it.

## Universe and window

Cheap instruments with real history, so the 2022+ regime cannot be the whole sample:

| instrument | E8 analogue | cost RT | history |
|---|---|---|---|
| `ym` + `ym_deep` | DOW.C 1.3bp | 1.3 | 2015-01 → 2026-03 (11y) |
| `mnq` | NSDQ.C 0.7bp | 0.7 | 2019-05 → 2026-06 (7y) |
| `mym` | DOW.C 1.3bp | 1.3 | 2022-01 → 2026-06 |
| `mes` | SP.C 1.2bp | 1.2 | 2023-01 → 2026-06 |

The 11y DOW series is the discipline: `equity-gapfade-is-post-2022` showed the same
parameters scoring −0.12 Sharpe on 2015-21 and +0.95 on 2022-26. Any signal here must be
positive on **both** sides of that break or it is the same artifact wearing a new name.

## Signals — three families, fixed now, no fourth invented after seeing these

All are published, all are computed from daily closes only, and all execute identically:
enter at the OPEN of the session bar following the signal bar (enforced structurally by
`gauntlet.build_trades`), exit at the session close of that same day.

- **A — turn-of-month** (Ariel 1987; Lakonishok & Smidt 1988). Long from the last trading
  day of the month through the 3rd trading day of the next. **Zero free parameters.**
- **B — time-series momentum** (Moskowitz, Ooi & Pedersen 2012). Direction = sign of the
  trailing N-day close-to-close return, N ∈ {5, 20, 60}. Long *and* short.
- **C — volatility state** (Moreira & Muir 2017). Long when trailing 20d realized vol sits
  in the bottom tercile of its own trailing 1-year distribution.

## The control that decides A and C

A and C are **long-only equity exposure**. Over 2015–2026 the indices went up a great deal,
so both will show a positive Sharpe from beta alone and that number means nothing.

Each long-only signal is therefore scored against an **always-long session book truncated
to the same time-in-market** (same number of session-days, drawn to match the signal's
count), not against zero. The reported statistic is the *difference*. A signal that does
not beat its own time-in-market-matched beta is rejected regardless of its own Sharpe.

B is long/short and is scored directly, with the gauntlet mirror test applying.

## Gates — mechanical, via `research/gauntlet.run_gauntlet`

`.verdict == "PASS"` on: tradability, overlap audit, cost sensitivity, mirror test, regime
split, leave-one-out (instrument and year), CSCV PBO, deflated Sharpe. `n_trials` is the
**true** count of configs run in this study (3 families × the N grid × instruments), passed
honestly so the deflation is not understated.

Two additional E8-specific gates, because passing the gauntlet is not the same as passing
an evaluation:

1. **Both-eras rule.** Positive net Sharpe on 2015-2021 *and* 2022-2026 for the DOW series.
   A signal that only exists post-2022 is not deployable — that is exactly what the gap
   book was.
2. **Beta gate** (A and C only). Net Sharpe must exceed the time-in-market-matched
   always-long book. Stated above; repeated here because it is a rejection criterion.

## What is written down regardless of outcome

A memory file with the verdict. A null closes the last cheap cell in the E8 search and
means the honest conclusion is that E8 has no strategy in owned data — which is worth
knowing before more time is spent, and points at needing either a new data source or a
different venue.
