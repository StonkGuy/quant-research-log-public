# Venue expansion intake — 2026-08-08

## Decision

Pursue one **non-routing, delta-neutral crypto research lane** first:
pre-funded perpetual-perpetual funding and basis dispersion across Hyperliquid
and Kraken EEA, with Binance, Bybit, and Lighter as read-only comparators where
lawful and technically reachable.

Run a separate prediction-market data program, beginning with Kalshi and
Polymarket capture and contract-semantic normalization. Do not blend prediction
probability bets into the crypto alpha book.

No order routing, account opening, paid download, leverage, or live strategy
change is authorized by this intake. The Hyperliquid live pause remains in force.

## Why

The current Hyperliquid strategy is a small directional cross-sectional premium
with material phase and leverage uncertainty. A market-neutral lane should earn
only when a two-leg spread survives executable prices, funding, fees, and
operational friction.

Kraken is the leading Finland-oriented execution candidate: its official
materials describe an EEA derivatives offering, eligibility and appropriateness
requirements, public derivatives analytics, historical candles, and WebSocket
order books. Individual eligibility must be confirmed before any account or
trading action. Hyperliquid provides historical/predicted funding, asset contexts,
and L2 books. The repository already supports Hyperliquid, Binance, Bybit, OKX,
dYdX, Paradex, and Lighter through clients or data seams.

## Ranked opportunities

### 1. Pre-funded perp-perp funding/basis dispersion — build first

For BTC, ETH, or SOL, buy the cheaper perpetual and sell the richer one only
when expected realized funding plus expected basis convergence exceeds both
legs' executable costs, a margin-reserve charge, and a large uncertainty buffer.
Collateral stays pre-funded at both venues; transfers are maintenance only.

Frozen first universe: BTC, ETH, SOL by common listing/liquidity, not returns.
Primary pair: Hyperliquid--Kraken. Comparison panels: Binance, Bybit, Lighter,
and Paradex.

Hard-kill the lane if 2x-cost net PnL is non-positive; one-bar delay removes the
result; either leg cannot be quantity-matched inside the residual-delta cap;
realized funding is consumed by churn; results concentrate in one event/month;
or a transfer is required to remain hedged. No maker-on-one/taker-on-the-other
until maker telemetry and a queue/fill model are credible.

### 2. Prediction complete-set and semantic scanner — data only

First scan intra-venue binary complete sets: executable YES ask + NO ask + all
fees below $1. Separately map only truly identical Kalshi/Polymarket contracts.
A cross-venue title match is not a hedge: event definition, cutoff, official
source, correction/void policy, currency, and settlement process must match.

Hard-kill any semantic mismatch, any edge that vanishes at bid/ask plus fees,
any plan that requires taker fills without a wide buffer, or any cross-venue
claim with unmatched fill/settlement exposure. Passive market making is later
stage only; historical trades cannot recreate queue position or adverse selection.

Kalshi eligibility in Finland and Polymarket's restrictions/local-law suitability
must be confirmed directly with the venues. No geographic-control bypass.

### 3. Lighter XAU/XAG versus primary metals — second stage

Lighter documents experimental RWA perps, an oracle/mark transition, and
intentional API latency. During the primary-market session, test whether a live
executable residual to a hedgeable metal reference converges after costs. This
is a pricing-mechanism hypothesis, not free arbitrage. It is blocked until
historical Lighter books and a lawful primary-market hedge path are verified.
Never hold unhedged across the primary-market close.

## Explicit exclusions

- Transfer-latency "arbitrage": non-executable; hedges must already be funded.
- Cross-exchange midpoint comparisons without depth, fees, matched quantity, and both ACKs.
- HIP-3/synthetic stock or commodity perps as an E8 replacement: oracle, limit,
  and halt/settlement risk mean they are not a clean hedge.
- Automated Kraken EEA xStocks or Kraken FX perps: unsuitable under current
  Finland-oriented product rules.
- Generic prediction-market ML, sports/politics narratives, and passive quoting
  before durable L2/fill capture.

## Next bounded module

Build a read-only collector with no trading credentials:

1. Capture synchronized top-10 books, mark/index, predicted and realized
   funding, venue timestamps, receipt timestamps, and contract metadata every
   five seconds for BTC/ETH/SOL on Hyperliquid and Kraken.
2. Write append-only raw shards, checksum manifests, and daily normalized
   Parquet. Persist fee and funding-interval metadata with each run.
3. Collect 30 calendar days before allowing a frozen paper-fill test. Historical
   funding is feasibility evidence only, never a substitute for executable books.
4. Separately capture Kalshi/Polymarket L2/trades plus versioned
   rules/fee/settlement snapshots. Build a semantic hash before comparisons.

Then pre-register exactly one crypto-dispersion and one prediction-complete-set
family with selection/audit slices, base/2x/3x costs, stale-feed and delayed-
signal controls, and an unmatched-leg loss model. Do not tune after audit opens.

## Sources

- Hyperliquid [perpetual API](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals), [fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees), and [HIP-3 risks](https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-3-builder-deployed-perpetuals).
- Kraken [EEA derivatives](https://support.kraken.com/articles/derivatives-offerings-for-eea-clients), [eligibility](https://support.kraken.com/articles/360023786632-kraken-derivatives-eligibility?mode=consumerapp), and [market analytics API](https://docs.kraken.com/api/docs/futures-api/charts/market-analytics).
- Lighter [API](https://docs.lighter.xyz/trading/api), [fees/latency](https://docs.lighter.xyz/trading/trading-fees), and [RWA pricing](https://docs.lighter.xyz/trading/real-world-assets-rwas/rwa-pricing-mechanism).
- Kalshi [historical data](https://docs.kalshi.com/getting_started/historical_data), [order books](https://docs.kalshi.com/getting_started/orderbook_responses), and [fee schedule](https://kalshi.com/docs/kalshi-fee-schedule.pdf).
- Polymarket [order books](https://docs.polymarket.com/trading/orderbook), [fees](https://docs.polymarket.com/trading/fees), and [resolution](https://docs.polymarket.com/concepts/resolution).
