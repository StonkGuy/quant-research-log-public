# Pre-registration — Binance aggTrades input-specificity audit

Written 2026-08-08 before downloading the missing official aggregate-trade history and
before computing any return from the resulting flow panel.

## Question

The same frozen canary rules previously scored about 1.52 Sharpe with Binance inputs and
0.48 with Hyperliquid inputs. Hyperliquid's direct tape measures failed their untouched
holdout. The remaining bounded question is whether a Binance aggregate-trade proxy carries
incremental information on the Binance-input path, or whether the old Binance result was an
input-specific artifact.

This is a diagnostic added leg, not permission to change the live canary.

## Frozen data plan

- Universe: the deployed six logical coins, fixed independently of returns: BTC, ETH, SOL,
  DOGE, LINK, and AVAX, mapped to Binance USD-M USDT perpetual archive symbols.
- Provider: official free `data.binance.vision` USD-M `aggTrades` archives. No Databento or
  other paid pull is required for this question.
- Window: 2026-02-16 00:00 UTC through 2026-08-05 23:59:59 UTC, matching the already-used
  Hyperliquid tape study as closely as archive boundaries permit.
- Sources: monthly checksum-verified ZIPs for February through July 2026, plus the existing
  current-month seam's checksum-verified daily files through the latest closed UTC day
  (2026-08-07 at acquisition). The return audit remains hard-capped at 2026-08-05, so the
  two operationally unavoidable later stored days are not opened by this experiment.
- Canonical persistence: normalized raw trades and supported derived 1h flow bars under the existing
  `data/parquet/binance` store, with the existing archive manifest recording URL, checksum,
  byte count, timestamps, row counts, parse status, and output paths.
- Storage quote: the six monthly files total 2.53 GB compressed for February 2026; November
  2025 through February 2026 ranged 1.66-2.53 GB/month. The bounded six-month pull is
  therefore expected to be roughly 10-16 GB compressed, plus Parquet. Disk had 832 GB free
  at registration. Monetary cost is $0.
- Raw rows are deduplicated only by the full archive-trade identity. Reused
  `agg_trade_id` values are not treated as duplicates.

No symbol, date, or source may be changed after seeing flow returns. Provider failures may
shorten the common window but may not be filled with zeros.

## Frozen measure and timing

The existing archive seam supports flow aggregation through 1h, not directly at 4h. Store
1h bars, then sum buy and sell notionals into UTC-aligned, left-closed 4h bars before forming
the ratio below. This correction was made after a storage-only validation error and before
any flow return was computed; it does not change the measure, clock, universe, or window.

For each coin and 4h bar:

`flow = (aggressive_buy_notional - aggressive_sell_notional) /
        (aggressive_buy_notional + aggressive_sell_notional)`

The Binance `is_buyer_maker` flag fixes aggressor side: false means aggressive buy; true
means aggressive sell. Each coin's flow is normalized with a trailing 60-bar z-score using
only current and past bars. The score is consumed through the production path, whose final
weight decision lags the score; an explicit extra-shift audit must also be reported.

The only promotable challenger is:

`binance_flow = trend - carry_penalty * flow_z`, with deployed `carry_penalty = 1.0`.

References reported on identical common bars:

1. `binance_proxy = trend - carry_penalty * proxy_crowd`
2. `trend_only = trend`
3. sign-flipped flow mirror

No position-reconstruction proxy, blend, alternate bar size, alternate rolling window,
alternate sign, or penalty optimization is allowed. Configuration count is exactly one
challenger plus its diagnostic mirror and two references.

## Slices

- Selection/diagnostic slice W: 2026-02-16 through 2026-07-09 20:00 UTC, already exposed
  by the prior direct-crowding work.
- Audit-only slice H: bars strictly after 2026-07-09 20:00 UTC through 2026-08-05. It was
  used previously to audit Hyperliquid measures, but has never been opened for this Binance
  aggregate-trade measure.
- Full W+H is reported only as context. Parameters are frozen from mechanism and prior live
  configuration, not selected on W or H.

H is short and can reject a sign but cannot establish significance.

## Costs and execution

Every path must reuse the exact canary venue simulator, weight construction, volatility
scaling, spread gate, liquidation entry gate, rebalance clock, lots/minimum notionals,
funding, fees, stops, and base/2x/3x transaction-cost stresses. A lightweight return path
may be used only for debugging and cannot support the verdict.

## Falsification checks and gates

All must pass; falsification checks veto economic gates.

1. Data integrity: checksums, UTC order, exact-row duplicate check, common six-coin coverage,
   and no zero-fill of missing bars pass.
2. Timing: same-bar flow/return correlation is reported as mechanical; only lagged flow is
   traded. Random timestamp permutation must collapse the incremental result. An extra-bar
   shift must materially change the result or trigger investigation.
3. Mirror: flipping flow must reduce W Sharpe by at least 0.50 versus the challenger.
4. W effect and significance: challenger minus proxy Sharpe >= 0.30 and challenger t >= 1.5.
5. W stability: challenger beats proxy in both chronological halves of W.
6. H rejection gate: challenger minus proxy Sharpe >= 0.0 on H.
7. Absolute/cost gate: challenger has positive net Sharpe at base costs and remains positive
   at 2x; 3x is reported. It must beat `trend_only` on W and H.

## Outcome map

- Every gate passes: research candidate only; require a separate frozen long-history audit
  before any live proposal.
- H, mirror, timing, randomized timestamp, or cost gate fails: close the Binance-tape leg;
  no re-cut or new measure.
- W effect/significance alone fails while all veto checks pass: park as unsupported; no
  additional tuning on this window.
- Missing or corrupt data: data-blocked, repair only the frozen data plan, do not compute a
  partial-universe verdict.

Overfit risk is provisionally low from configuration count (one), but confidence remains
low because the available audit slice is short and related venue-input questions have
already been explored.
