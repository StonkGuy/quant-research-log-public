# Pre-registration — direct crowding from the HL fill tape vs the funding/premium proxy

Written 2026-08-06, before any return was computed on the tape. Data pull was still
running when the decision rules below were fixed.

## The question

The live canary scores `trend - carry_penalty * crowd`, where

    crowd = 0.5 * z(funding) + 0.5 * z(premium)

Both terms are **price-based proxies** for crowding: funding is high when longs pay, which
is *inferred* to mean longs are crowded. The whole-chain fill tape
(Hyperliquid's public node-fills archive) contains every fill with the account
address and an Open/Close Long/Short tag, so crowding can be measured **directly** —
who is actually positioned which way — rather than inferred from its price shadow.

Two open puzzles make this worth the pull:

1. `canary-crowd-penalty-is-load-bearing` — the penalty is what keeps the book alive
   (pure trend is dead post-2022), so improving the crowd term is the highest-leverage
   change available to the live strategy.
2. `canary-edge-is-binance-input-specific` — identical rules earn 1.52 Sharpe on Binance
   funding/premium and 0.48 on Hyperliquid's own, while prices agree to 0.99+. Either
   HL's price-based proxy is a poor crowding measure, or the Binance result is an
   artifact. A direct measure adjudicates: if tape-crowding on HL beats HL's proxy, the
   proxy was the problem.

## What the tape actually permits (checked before writing this)

Every fill appears **twice** — once per side, same timestamp/coin/px/sz, one
`crossed=False` maker and one `crossed=True` taker with opposite `dir`. Consequence:

**Aggregate net positioning across all accounts is identically zero.** A perp is
zero-sum in position space. So "net crowd position" over the whole tape is not a signal,
it is a parsing bug waiting to happen. Any measure must break the symmetry by
conditioning on a subset. Two ways to do that, both pre-registered:

- **A — taker flow imbalance (OFI).** Signed taker volume, `crossed=True` only, `B` = +,
  `A` = −, divided by total bar volume. Aggression is not symmetric, so this is nonzero.
- **B — small-account net positioning.** Partition accounts by total notional traded over
  the window; the non-professional remainder has a genuine net position, offset by market
  makers. Signed position delta per fill: Open Long +sz, Close Long −sz, Open Short −sz,
  Close Short +sz; cumulated, then rolling-z'd. This is the measure that actually matches
  the word "crowding" — the proxy's target quantity, observed instead of inferred.

Account cut for B is fixed here, in advance: **exclude the top 20 accounts by maker
volume share** (the liquidity providers). Reported alongside a bottom-90%-by-notional cut
as a robustness check. Both are reported whatever they show; neither is selected on
result.

## Window and its power, stated honestly

2026-02-07 → 2026-08-05, 180 days, ~1,080 4h bars per coin. Universe = the 6 live canary
coins (BTC ETH SOL DOGE LINK AVAX).

**This window is thin and it is the flat era.** Per `canary-fade-2026-verdict`, 2026-era
gross Sharpe is −0.54 and the last 90d carry t=0.13. So the deployed proxy crowd will
score badly here too. That is why every decision rule below is **relative** — direct vs
proxy on the *same* bars — and why no result here can deploy on its own. Tape coverage
begins 2025-07-27; a positive lead triggers a pull back to coverage start before anything
touches live sizing.

## Decision rules (fixed now)

Primary comparison: substitute each direct measure for `crowd` in the live score and run
the **identical** weight construction, vol scaling, spread gate, rebalance and cost model
already in `research/canary_crowd_vs_trend.py`. Compare against the deployed
funding/premium crowd over the same bars.

A direct measure is a **live lead** only if all three hold:

1. Beats the proxy crowd by **≥ 0.3 Sharpe** on the same window.
2. Same sign of effect in **both halves** (2026-02-07..2026-05-06, 2026-05-07..2026-08-05).
   The book earned in May and has been flat since; a measure that only works in one half
   is the fade re-labelled.
3. Beats `trend_only` on the same window — otherwise it is a decorative term, which is
   exactly the failure mode `canary_crowd_vs_trend` was built to catch.

Failing any of the three: report and stop. No sweep of the account cut, no re-pick of the
bar size, no third measure invented after seeing these two.

`carry_penalty` is swept (0, 0.5, 1.0, 1.5, 2.0) for **shape only** — a real dimension is
monotone-then-turning, a fitted artifact is spiky. The sweep does not select the reported
number; 1.0 (the deployed value) is the headline for every measure.

## Falsification checks that must pass before any number is believed

- **Zero-sum assert.** Net position delta summed over *all* accounts per coin per bar must
  be ~0. If not, the Open/Close sign convention is wrong and every result is garbage.
- **Lag assert.** OFI correlates with the *same-bar* return mechanically — that is
  microstructure, not prediction. Every measure enters the score `.shift(1)`, and the
  test asserts a same-bar correlation exists while the traded signal uses only lagged
  values. A direct measure that only works unlagged is a lookahead, not an edge.
- **Mirror test.** Sign-flipping the measure must flip the gross result antisymmetrically.
- **Coverage.** Bars where a coin has <50 fills are masked, not zero-filled — a quiet bar
  is missing data, and zero-filling it would read as "not crowded".

## What gets written down regardless of outcome

A memory file with the verdict either way. A null here is worth as much as a hit: it
closes the "the proxy is the problem" branch of the Binance-specificity puzzle and points
the remaining suspicion at the Binance side being an artifact.
