# Pre-Registration — "The Close" (Roadmap Tier 4.1)

**Written 2026-07-29, BEFORE any close-hour statistic was computed.**
Nothing in this file was written after seeing a result. Its purpose is to make the
falsification criteria un-negotiable after the fact.

---

## 1. Why this family, and why it is not a repeat

Appendix A of `ALPHA_ROADMAP_2026-07.md` closes almost every intraday family. This one is
explicitly flagged as *not cleanly closed*:

> c23 | Close momentum | Died on a **mis-calibrated state gate** (zero-trade artifact) —
> mechanism never cleanly tested

and Tier 4.1 names it as the top mechanism-first hunt:

> The gap family monetizes the *open*; the close is the other structural liquidity event on
> the same 1m data we already own.

Two structural properties make it worth the compute:

1. **Intraday-flat by construction.** Entry and exit both occur inside one session, so the
   position pays **zero overnight swap**. Law 2 says swap is the binding cost for CFD holds
   (the multistrat book died at net 0.33 Sharpe purely on swap). A close strategy inherits
   the same structural advantage that makes the gap book viable: net = gross − txn only.
2. **A named, non-statistical mechanism.** Index MOC (market-on-close) auctions concentrate
   a large, predictable, price-insensitive order flow into the final minutes of the cash
   session. Index funds, ETF creation/redemption, and rebalancing programs must print at
   the official close. This flow is *mechanically absent* in commodity and FX futures,
   which have no cash MOC auction.

Property 2 is what makes this testable rather than mined. It gives a fingerprint.

---

## 2. Hypotheses

**H1 — Close continuation (MOC pressure).** In equity index futures, the return over the
final window into the cash close is positively predicted by the day's return up to the
start of that window. Mechanism: index rebalancing and ETF flow are directionally
correlated with the day's move, and must execute at the close.

**H2 — Close reversal (liquidity premium).** The opposite sign: the last-hour move
overshoots and partially reverts into the settlement print, paying a premium to whoever
absorbs the auction imbalance.

H1 and H2 are mutually exclusive in sign but both are admissible mechanisms. I do **not**
pre-commit to a direction; I pre-commit to the direction being *the same across the index
complex* and *stable across time* (see §3).

**H0 — Null.** Last-hour returns are unpredictable from same-day information, and any
apparent structure is a multiple-comparisons artifact across instruments × windows.

---

## 3. The falsification fingerprint (the load-bearing test)

This is the part that must not be renegotiated after seeing numbers.

If the effect is genuinely MOC-driven, it must satisfy **all four**:

- **F1 — Present in the US index complex.** MNQ, MYM/YM, MES, M2K. These track cash
  indices (Nasdaq-100, Dow, S&P 500, Russell 2000) whose constituents settle in a real
  16:00 ET closing auction.
- **F2 — Absent (or materially weaker) in no-auction instruments.** CL, NG, GC, ZC, ZS,
  6E, 6J. These have no cash MOC auction. If the "effect" is equally strong in crude oil
  and the yen, the mechanism claim is **false** and what I have found is an artifact of
  intraday vol seasonality or a data convention — regardless of how good the Sharpe looks.
- **F3 — Keyed to the *underlying cash* close, not the futures clock.** The effect should
  align to 16:00 ET for US indices, 16:30 London for FTSE, 15:00 Tokyo for NKD — not to a
  common UTC hour and not to the futures' own 17:00 ET settlement. A common-UTC-hour effect
  is a timezone artifact, not an auction.
- **F4 — Sign stability across regimes.** Same sign in 2015–2019, 2020–2021, 2022–2024 and
  2025–2026 on the 11-year Dow series. A sign flip means regime luck (Appendix B failure
  mode 5), not mechanism.

**Pre-committed kill rule:** if F1 and F2 do not *both* hold in the descriptive pass, the
family is closed and recorded as a dead end with blocker = "no auction fingerprint —
apparent structure is cross-instrument, therefore not MOC." No further parameter search.
I will not rescue the result by reframing it as a different mechanism after the fact.

**Discriminating outcome table (written in advance):**

| F1 index | F2 controls | Reading |
|---|---|---|
| effect | no effect | mechanism supported → proceed to Stage 5 |
| effect | same effect | **artifact** → kill, record dead end |
| no effect | no effect | H0 → kill, family closed honestly |
| no effect | effect | mechanism inverted/absurd → kill, investigate data bug |

---

## 4. Method constraints fixed in advance

- **Descriptive pass has zero free parameters to optimize.** Windows are fixed by the
  mechanism, not searched: the conditioning return runs from the cash open to T−W, and the
  measured return runs T−W to the cash close, for W ∈ {15, 30, 60} minutes. Three windows
  reported for *all* instruments, always — no per-instrument window selection.
- **Causality.** Every conditioning variable uses only bars strictly before the entry bar.
  Entry fills at the *next* bar's open after the signal bar closes.
- **Costs from `E8_REAL_COSTS.md` (not included in this public copy)**, per instrument, applied round-turn, before any
  economic claim. Indices ~0.7–2.4bp RT. Zero swap (intraday-flat).
- **Holdout.** For the 11-year Dow series: 2015-01-01 → 2022-12-31 is development;
  **2023-01-01 → 2026-03-09 is holdout and is not opened until Stage 6.** For the 2022+
  instruments: 2022–2024 development, 2025–2026 holdout.
- **Trade-count / overlap audit** is mandatory on every economic number (Era 6's killer).
- **No result is quoted from a delegated agent without local reproduction** (Appendix B
  failure mode 8).

## 5. What would make me stop early

- Any instrument's "effect" traceable to a session-boundary or roll convention in the data.
- Trade counts implying overlap (>1 concurrent position per instrument-session).
- Effect size below round-trip cost — reported as such, not sized up with leverage.
