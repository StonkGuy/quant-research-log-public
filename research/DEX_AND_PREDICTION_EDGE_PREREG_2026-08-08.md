# DEX arbitrage and prediction-market alpha — pre-registered research plan, 2026-08-08

## Decision

Run three separate, public-data research lanes.  They are not additions to the
paused Hyperliquid directional canary and they do not authorize an account,
wallet, order, transfer, or geography-control workaround.

The user explicitly asked for (a) crypto arbitrage *between DEXes* and (b)
prediction-market edge as a distinct program.  This document keeps those
questions separate.  The two prediction lanes are informational alpha, not
arbitrage; the rule-graph lane below is a third, hybrid structural screen.

## Read-only feasibility snapshot

At `2026-08-08T13:02:21Z`, public Hyperliquid native L2 and Lighter public L2
were sampled at `$1,000` notional.  Prices were executable VWAPs, not
midpoints.  Positive means the named sale bid exceeded the named purchase ask.

| Coin | Sell Lighter / buy HL (bp) | Sell HL / buy Lighter (bp) |
| --- | ---: | ---: |
| BTC | +0.339 | -0.693 |
| ETH | -1.190 | -0.261 |
| SOL | -0.864 | +0.033 |

There was no entry spread remotely near the minimum unwind budget: Hyperliquid
charges 4.5 bp for each taker leg, so an HL--Lighter round trip has a bare 9 bp
HL fee floor before book impact, Lighter's intentional delay, funding, or
one-leg risk.  This snapshot is a connectivity/cost sanity check, never a
return observation.  The installed CCXT Hyperliquid adapter failed while
loading markets, while public native Hyperliquid L2 worked; the collector must
use the repository's native HL feed rather than interpret that adapter failure
as missing venue data.

## Lane 1 — Hyperliquid--Lighter perp basis and funding differential

### Mechanism

Pre-fund both venues.  For only linear BTC, ETH, and SOL perps, simultaneously
buy the cheaper executable ask and sell the richer executable bid.  Close after
a fixed expiry or funding settlement.  Net result is:

```
locked entry basis + realised funding received - realised funding paid
- both venue fees - executable book impact - adverse delayed hedge
- distinct-collateral/margin and forced-one-leg-unwind cost
```

This is relative value, not transfer arbitrage: moving collateral after a
signal is disallowed in the model.  Hyperliquid and Lighter fund hourly and
share the ordinary 0.01%/8h interest component, so normal carry should largely
cancel.  The hypothesis is only that rare local-flow or mark/index differences
create an executable dislocation.

### Frozen 30-day collection and test

Collect append-only raw public data for 30 calendar days, then create
deterministic Parquet derivatives:

1. Full L2 books, trades, marks/indexes, funding/predicted funding, event
   timestamp, local-receipt timestamp, and sequence/gap status from both
   venues.
2. Exact two-direction executable VWAPs at `$1k`, `$5k`, `$10k`, and `$25k`.
   A book is invalid if the requested quantity cannot be swept.
3. Contract metadata, fee tier observed without authentication, and a clock
   offset/REST-resync record.  Lighter's documented 300 ms taker and 200 ms
   maker/cancel delay is charged; its zero Standard fee is never treated as
   zero execution cost.
4. A simulated simultaneous entry, plus a hostile fallback where one leg is
   delayed, rejected, or liquidated at the next executable book.

The initial implementation is `data.dex_basis_snapshot_service`: it persists
native HL and Lighter public REST L2 together with current funding/mark/index
state into immutable raw JSONL and normalized Parquet batches.  Its cadence is
valid for the slow carry screen only.  It intentionally does **not** claim the
event ordering needed for Lane 2; WebSocket trades and sequence-aware queue
reconstruction are a later, explicit expansion.

The collector is installed as an isolated VPS service, with a 20-second cadence,
20-level books, 10-minute immutable flushes, 400 MB memory cap, and no
credentials beyond the service environment's ordinary process setup.  It was
verified active after one durable raw/Parquet smoke batch on 2026-08-08.  This
service does not call an order, wallet, or transfer endpoint.

Select neither symbol nor threshold from returns.  The fixed promotion gate is
at least 30 timestamp-valid, independent opportunities at one fixed size,
positive net PnL in the untouched final 10 days, positive after 2x costs, and
positive conservative one-leg liquidation value.  Reject if either the median
or 25th-percentile net carry is nonpositive in the 20-day selection window, or
if more than 1% of qualifying signals cannot hedge within the pre-recorded
bound.  Report 1x/2x/3x costs regardless.  Overfit risk is initially low
(no return-selected parameters), but evidence is currently zero.

### Why other DEXes wait

Paradex is monitor-only: its published v2 funding basket explicitly includes
Hyperliquid and Lighter and smooths it, so it is not an independent first
hedge.  dYdX waits until this basic execution seam demonstrates a measurable
opportunity.  Drift JIT auctions and keeper liquidations are interesting
execution-option studies, but require dedicated infrastructure and a fill
priority model; public displayed quotes are insufficient.  AMM/cross-chain
"arbitrage" is not in this first lane because bridge latency, gas and MEV break
atomicity.  HIP-3/synthetic perps are not substitutes for canonical-coin
contracts because oracle/deployer/settlement risk changes the payoff.

## Lane 2 — Lighter maker-first fill, immediate Hyperliquid hedge

This is the higher-upside hybrid of DEX microstructure and cross-venue hedging.
Place no order in this study.  Use Lane 1's books/trades to *shadow fill* a
Lighter post-only order only after observed market trades consume all displayed
queue ahead.  At fill receipt plus the documented latency, hedge at the
Hyperliquid executable book.  Score adverse selection at 1, 5, and 30 seconds.

Pre-registered rejection: fewer than 200 conservative shadow fills, or
fill-rate-adjusted captured half-spread minus HL hedge cost minus the 99th
percentile adverse move is nonpositive at `$1k`.  A touch of the displayed
price is not a fill.  This lane cannot be promoted without a queue position and
cancel-race model, even if a midpoint backtest looks attractive.

## Lane 3 — crypto threshold prediction-market CLOB lag

This is a prediction-market alpha study, **not** a DEX arbitrage claim.
Freeze the universe to BTC/ETH markets with an explicit deterministic price
source, 1--24 hours to expiry, and spot within 1% of the barrier.  Save the
complete rules and source URL hash before each observation.

The single trigger is a 20 bp one-second external spot shock *toward* the
barrier while the Polymarket best quote has not moved in the prior 500 ms.
Simulate the next executable FOK entry, then an executable opposite-depth exit
at a fixed 60 seconds.  Charge actual Polymarket fees on both sides, then 1x,
2x, and 3x cost plus two seconds of extra latency.  Store raw Polymarket market
WebSocket L2/trades and independent external spot trades/books with exchange,
event and local-receipt timestamps.

Use 60 days to collect the fixed study and preserve the next 30 days untouched.
Reject unless the untouched period has at least 500 non-overlapping shocks,
positive net mean and median, `t > 2`, at least 55% net winners, survives 3x
cost/latency, and beats both random-time and Polymarket-book-only controls.
No probability model, retuned volatility feature, or threshold search is
allowed.

## Lane 4 — resolution-source finality latency

This second prediction alpha is deliberately non-crypto and has the cleanest
causal payoff.  Include only a market whose full rules name one
machine-readable primary source and an exact cutoff.  Freeze the complete
rules/source hashes before capture.  When the source's received publication is
unambiguously final, simulate buying the confirmed winning side at full
executable ask depth at local receipt plus a fixed two seconds.  Record fixed
one-minute/five-minute exits and ultimate resolution.

Collect a 60-day selection window and one untouched 30-day audit.  Reject
unless the audit has at least 200 eligible final decisions, positive net mean
and median, at least 55% winners, a pass at 3x cost/latency, and **zero**
rule/source mismatch, source revision, dispute, or clarification
contamination.  This is public-information latency, never risk-free
arbitrage; any uncertainty about resolution rejects the observation.

## Lane 5 — rule-graph structural parity (hybrid, later)

Keep the existing Polymarket complete-set/negative-risk/Pascal collector
separate from informational alpha.  A manual relation registry can later
certify only exact payoff identities: complete binary sets, fixed-outcome
negative-risk conversions, exact same-source threshold nesting, mutual
exclusivity, or exhaustive partitions.  An LLM may nominate a pair but never
certify it.  Require full rules, source/cutoff/void equivalence, live fees,
depth, and worst-case legged liquidation.  No title matching, augmented
negative-risk, placeholders, or "Other" outcomes.

## Sequencing and non-negotiables

1. Build the shared raw DEX collector for Lanes 1--2 first; it has the shortest
   path to a hard reject and no account dependency.
2. In parallel, collect public Polymarket L2/rules and time-stamped external
   data for Lanes 3--4; do not calculate a return series until the frozen
   collection window ends.
3. Run the rule-graph collector only as a separate structural screen.  It must
   never be combined with a forecast signal to rescue a failed lane.
4. Persist raw records to disk before every derived result.  No paid download
   is needed for this phase; if one becomes necessary, quote the complete plan,
   record a cap, seek operator authority, and save the raw response
   immediately.

No lane changes Hyperliquid routing: real order routing remains paused and the
existing paper lane continues to collect its own data.  Any future execution
requires verified venue eligibility and fresh, explicit operator authority.

## Sources

- Hyperliquid [perpetual API](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals), [funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding), and [fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees).
- Lighter [WebSocket](https://apidocs.lighter.xyz/docs/websocket-reference), [fees and latency](https://docs.lighter.xyz/trading/trading-fees), [matching](https://docs.lighter.xyz/perpetual-futures/orders-and-matching), and [marking](https://docs.lighter.xyz/perpetual-futures/fair-price-marking).
- Polymarket [market WebSocket](https://docs.polymarket.com/market-data/websocket/market-channel), [real-time data](https://docs.polymarket.com/market-data/websocket/rtds), [fees](https://docs.polymarket.com/trading/fees), and [resolution](https://docs.polymarket.com/concepts/resolution).
- Prior structural screen: `PREDICTION_DEX_STRUCTURAL_ARB_FINDINGS_2026-08-08.md`.
