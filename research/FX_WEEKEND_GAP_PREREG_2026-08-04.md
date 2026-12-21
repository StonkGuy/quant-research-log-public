# Pre-registration — FX weekend-gap leg for the E8 intraday-flat book (2026-08-04)

Written **before** any FX gap statistic is computed. Nothing has been run on this data beyond the
integrity checks recorded below.

## Why this is not already closed

`E8_GAPFADE_SPEC.md` (not included in this public copy) rules out "bonds/FX/ags (no real cash gap, not E8-tradeable)". Both halves of
that dismissal are wrong for FX, and the instrument dump proved the second half:

- **E8 lists 28 FOREX instruments** (`results/e8_instruments.json`), and they map **1:1** onto the
  28 `data/parquet/forex_yf/*_1d.parquet` files. FX is the *largest* E8 asset class and the
  **cheapest** (~0.5 bp RT vs 1.2 / 1.5 / 2.4 bp for SP / XAU / WTI).
- FX has **no daily** cash gap — true, it trades ~24/5. But it has a **weekend** gap: the market
  closes Friday ~22:00 UTC and reopens Sunday ~22:00 UTC, and weekend news prices into a single
  thin-liquidity reopen. That is a real gap and the deployed mechanism has never been pointed at it.

Data integrity verified before writing this: the daily parquets contain **Mon-Fri bars only**
(EURUSD: 1010 Mon / 1008 Tue / 1012 Wed / 1010 Thu / 1012 Fri, 2007-01 -> 2026-06), no Saturday or
Sunday bars. Monday-open vs Friday-close is therefore a genuine weekend gap, not a stitched
continuation.

## Mechanism and direction — declared a priori

**FADE.** Reasoning, fixed now and not revisable after seeing results: the weekend reopen is the
thinnest liquidity of the FX week, and a thin-liquidity repricing of accumulated weekend news
overshoots. This is the same reasoning that makes equity cash opens fade in the deployed book.
CONTINUE will be computed and reported **only** as the fade-vs-continue artifact test the spec
requires (as GOLD_fade −1.93 vs GOLD_cont +1.23 was), never as an alternative to promote.

## Design

Two stages. Stage 1 establishes existence on 19 years; stage 2 is the causal confirmation.

### Stage 1 — daily, all 28 pairs, 2007-01 -> 2026-06

- `gap = (Monday open − Friday close) / Friday close`.
- `ATR = mean(high − low)/close over the prior 20 completed daily bars` — **fully lagged**, no
  Monday data in it.
- Fire if `|gap| >= 0.5 * ATR`. Threshold is the deployed book's 0.5; **not tuned**.
- Direction: FADE (short a gap up, long a gap down).
- Entry at Monday open, exit at **Monday close** — intraday-flat, zero swap, matching the book's
  defining constraint.
- Cost **2.0 bp RT** — 4x E8's real ~0.5 bp FX cost. Deliberately punitive, because entering "at
  the open" after observing the open print is an idealization at daily resolution and the haircut
  must absorb it.
- Pooled equal-weight across all 28 pairs. **No per-pair selection at any point.**

### Stage 2 — hourly causal confirmation, 7 majors, 2023-09 -> 2026-06 (~145 weekends)

- `gap = (Monday 00:00 UTC open − Friday last close) / Friday last close`. The Sunday 22:00/23:00
  UTC reopen bar is present in only 79 of ~145 weekends, so it is **excluded**; measuring from
  Monday 00:00 means part of the gap has already been absorbed. This makes stage 2 strictly
  **conservative**, which is the correct direction for a confirmation.
- Wait the first 2 hourly bars (the opening-ATR analogue), **enter on the next bar** — causal, same
  anti-lookahead rule as the deployed book. Exit at the Monday 21:00 UTC close.
- 2% protective stop, resolved intrabar with the stop assumed to fill first (conservative), same as
  `resolve_exit`.

## Kill rules (binding, conjunctive)

- **F1** Stage-1 pooled net Sharpe > **+0.50** at the 2.0 bp cost.
- **F2** Break-even cost multiple >= **3x** the real 0.5 bp E8 FX cost.
- **F3** Net bp/trade > 0 in **>= 13 of the 19** calendar years (2007-2025; 2026 is partial and is
  reported but not counted).
- **F4** |rho| of daily P&L with the incumbent 3-leg book <= **0.30** on the overlapping window.
- **F5** Stage-2 causal hourly Sharpe > **0** with the **same sign** as stage 1. A stage-1 result
  that does not survive a causal entry is an artifact, not an edge.
- **F6** Deflated Sharpe passes at **n_trials = 4** — fade and continue, times the two stages.
- **F7 Incremental.** Added to the book at risk_weight 0.5, the 4-leg book must beat the 3-leg on
  **both** full-sample Sharpe **and** purged-block OOS median, on the overlapping window. Both,
  conjunctively — per the block-median defect recorded in `DOW_LEG_PREREG_2026-08-04.md`. Weights
  must be the **deployed** equal-risk weights, per `WTI_LEG_FINDINGS_2026-08-04.md`.

- **F8** If all pass, the result is a **proposal**: dry-run plus >= 20 paper sessions before it
  governs live orders. No `execution/` change in this session regardless of outcome.
- **F9** If any fails, FX weekend-gap is **closed** and recorded, and the spec's "no real cash gap"
  line is corrected to say what actually rules FX out.
- **F10** No threshold tuning, no ATR-window tuning, no per-pair or per-currency-bloc subsetting, no
  window trimming, no direction flip, no "majors only" retreat after seeing the pooled number.

## Known limitations, stated up front

- Yahoo FX quotes are a **proxy** for E8's CFD feed — the same standing proxy limitation the whole
  book carries, and it bites harder here because the weekend reopen is exactly where a retail CFD
  broker's spread widens most. F2's 3x break-even hurdle exists to absorb this; if the edge needs
  tight reopen spreads it will not survive it.
- 28 pairs are built from ~8 currencies, so the effective independent sample is far below
  28 x 1010. F3's year-consistency requirement is the guard against a few correlated blocs
  carrying the pooled result.
- One signal per pair per week caps density at ~1450 signals/yr before the ATR filter.
