# Awesome Quant intake — 2026-08-08

Read-only intake of `wilsonfreitas/awesome-quant` against the current E8 and
Hyperliquid blockers. A listing is not evidence of alpha; no package is approved
for production merely by appearing here.

## Worth a bounded follow-up

1. **Tessera API — highest relevance.** It advertises order-flow-enriched OHLCV,
   funding, and positioning derived from raw Hyperliquid trades. Audit its exact
   symbol/history coverage, point-in-time field semantics, pricing, and raw-to-bar
   reproducibility. Adopt only if it supplies materially older causal history than
   the current direct-HL tape. This could reopen a data-blocked added-leg test; it
   does not rescue the already-failed short direct-tape test by itself.
2. **hftbacktest — execution research only.** Its queue-position and latency models
   fit the deferred maker-dwell/repeg question. It requires full tick/order-book data
   and venue-appropriate matching assumptions, so it should not be bolted onto the
   4h alpha backtest or used to claim fills from candle data.
3. **purgedcv — independent validation benchmark.** Compare its purging, CPCV, PBO,
   and Deflated Sharpe implementation with the repository's existing validation
   surfaces. Integrate only a missing, testable primitive; replacing the mature local
   stack wholesale would add dependency risk without adding edge.
4. **pysystemtrade — reference design, not an E8 strategy.** Its diversified futures
   trend/carry and portfolio machinery is relevant if genuinely long pre-2022 futures
   history is acquired. It cannot fix the current E8 regime/sample failure and does
   not model the prop evaluation wrapper out of the box.

## Not immediate fits

- Options/volatility packages offer genuine convex instruments, but the current E8
  contract trades futures CFDs, not options. They become relevant only with a new
  permitted instrument/venue class.
- Indicator collections, generic ML frameworks, and broad backtester replacements do
  not address a current blocker and would expand the search surface.

## Decision

Run one metadata/coverage audit of Tessera first. In parallel research time, retain
hftbacktest for the maker-fill project. Do not start a new signal sweep from the list.
For E8, the binding dependency remains clean pre-2022 history or a genuinely new
instrument class; no listed library changes that conclusion.

