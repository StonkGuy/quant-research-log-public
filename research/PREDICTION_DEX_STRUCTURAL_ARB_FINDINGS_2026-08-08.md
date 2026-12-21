# Prediction-DEX structural-arbitrage intake — 2026-08-08

## Verdict

Two genuine payoff identities exist and are worth collecting data for. Neither
has yet produced evidence of an executable profit after full depth, fees, and
one-leg risk:

1. **Polymarket CTF / negative-risk parity** is a real on-chain conversion
   mechanism, but CLOB legs are not atomically executable as a portfolio.
2. **Pascal--Polymarket mirrors** provide an explicit cross-DEX payoff mapping,
   unlike a title-based comparison. A current read-only snapshot found the link
   already tightly quoted, not a free spread.

This is a data-first research result, not authorization to trade. All venue
eligibility, geographic restrictions, and terms must be observed; non-custodial
technical access is not a permission to bypass controls.

## The real Polymarket identities

### Standard binary complete set

Polymarket documents that splitting one pUSD creates one YES and one NO, and
merging equal YES/NO returns one pUSD. For size `q`, scan both directions using
full depth, not midpoint:

```
buy-and-merge edge = q - VWAPask(YES,q) - VWAPask(NO,q) - fees - ops - buffer
split-and-sell edge = VWAPbid(YES,q) + VWAPbid(NO,q) - q - fees - ops - buffer
```

Both mint/merge operations are atomic. The two CLOB orders are not. FOK makes
each individual order all-or-nothing, but not a two-order package; the batch
endpoint may return mixed results. Any apparent edge is therefore a *legged
inventory opportunity* until a proven atomic multi-leg facility exists.

### Fixed-outcome negative-risk events

For a non-augmented event with exactly one winner, a NO token for outcome `i`
converts atomically into one YES token for every other outcome. More generally,
for a set `S` of NO tokens:

```
sum(NO_i for i in S) -> (|S|-1) pUSD + sum(YES_j for j not in S)
```

before the adapter's actual conversion fee. The first research scan buys an
executable NO basket, reads the live adapter fee, simulates conversion, and
values the output YES basket at executable bids. It excludes all augmented
negative-risk events, placeholders, and "Other" outcomes: their definition can
change after launch.

### Semantic dominance (later, manual-only)

If rules prove `A => B` under the same source, cutoff, boundaries, and void
terms, then `YES(B) + NO(A) >= 1` at settlement. Exact threshold ladders can
therefore be scanned, but a human-reviewed semantic-relation registry is a hard
precondition. An LLM may nominate pairs; it may never certify a payoff identity.

## Cross-DEX finding: Pascal mirrors Polymarket exactly in metadata

Pascal's public market metadata nests a Polymarket reference containing the
Polymarket slug, condition id, winning outcome-token id, and reverse token id.
Its specification states that the referenced winning Polymarket token resolves
the Pascal market to `1`, and the reverse token resolves it to `0`. This is the
first screened cross-DEX relation that is mechanically explicit.

Read-only snapshot, 2026-08-08:

- 1,034 unresolved Pascal markets;
- 1,015 carried a Polymarket reference;
- 28 referenced markets recorded Pascal 24-hour taker activity;
- 18 had two-sided books on both venues;
- the best raw same-payoff hedge was **-0.001 pUSD/share before either venue's
  fee, latency, or fill risk**.

The snapshot was deliberately sorted by numeric price because the public
Polymarket response did not arrive in best-price-first order. It is a
feasibility check only, not a return series. It rejects any claim of an obvious
current Pascal--Polymarket arbitrage.

Potential pair directions, once lawful execution is separately available:

```
PM long / Pascal short: Pascal executable bid - PM executable ask - all costs
Pascal long / PM synthetic short: PM executable bid - Pascal executable ask - all costs
```

The second direction requires pre-split Polymarket inventory. Pascal currently
documents private-beta invite-code and geographic/account restriction surfaces;
it remains data-only regardless of an apparent quote.

## Other DEX screen

- **Limitless:** public Base CLOB, FOK/FAK, complete sets and negative-risk
  mechanics. It is a useful secondary scanner for exact recurring crypto-price
  ladders, but current taker fees are too large for small cross-venue spreads.
  Do not equate its same-looking markets to Polymarket contracts.
- **Myriad:** quote endpoint and split/merge make an intra-venue check possible,
  but its observed open-market density is low and AMM impact is central. Lower
  priority.
- **Opinion/Azuro/Omen:** no verified exact external payoff mapping or public
  execution/data advantage that beats the two lanes above. Do not spend build
  time there now.

## Pre-registered first build

Build a read-only **Polymarket--Pascal structural collector**, with no private
keys, account calls, or order submission:

1. Store raw Polymarket event/market metadata, rules text hash, condition/token
   ids, CLOB fee/delay/min-size metadata, full-depth book events, and receipt
   timestamps.
2. Store raw Pascal market metadata, nested Polymarket reference, full-depth
   book/trade events, fee/rebate terms, venue sequence, and receipt timestamps.
3. Independently resync REST books after WebSocket gaps. Never assume API list
   ordering is executable ordering; sort bids descending and asks ascending.
4. Run at least 14 calendar days. Report opportunities at fixed sizes only
   (`$10`, `$50`, `$100`) with base, 2x, and 3x cost/residual scenarios.
5. A candidate needs an exact semantic relation, both-leg depth, positive
   worst-case residual liquidation value, and a stable edge after a simulated
   250 ms delay. It must then pass a frozen seven-day shadow-fill evaluation.

## Absolute vetoes

- No market-title matching across venues.
- No augmented negative-risk, placeholders, or "Other" tokens.
- No midpoint, last-trade, or visible-size-only claims.
- No post-resolution purchase described as arbitrage: UMA disputes and rule
  clarification make it a settlement-risk trade.
- No maker-rebate assumption; rebates depend on real fills and program rules.
- No live trial unless the operator confirms eligibility and explicitly grants
  new-trading authority.

## Primary sources

- Polymarket [CTF split/merge](https://docs.polymarket.com/trading/positions/manage), [negative-risk conversion](https://docs.polymarket.com/concepts/negative-risk), [order types](https://docs.polymarket.com/trading/orders/overview), [market fees](https://docs.polymarket.com/v2-migration), and [resolution](https://docs.polymarket.com/concepts/resolution).
- Pascal [public market and book API](https://docs.pascal.trade/), including its
  documented Polymarket reference fields.
- Limitless [CLOB/complete-set overview](https://docs.limitless.exchange/) and
  [programmatic order types](https://docs.limitless.exchange/developers/programmatic-api).
