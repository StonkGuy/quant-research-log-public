# Data And Alpha Loop Refresh - 2026-06-07

## Scope

This note records the June 7 operator refresh. It is a data/runtime refresh, not
a strategy-selection run, wrapper optimization, or final-test reopen.

## Data Refreshed

- Incremental Binance market refresh updated configured `1h`, `4h`, and `1d`
  OHLCV plus funding through about `2026-06-07T05:04Z`.
- Incremental Binance public-state refresh updated open interest, basis,
  taker-flow, and long/short ratio through about `2026-06-07T05:04Z`.
- No aggTrade/archive-flow backfill was opened in this pass.

## Alpha Runtime

- `main.py paper-alpha-batch-once --starting-equity 10000` completed.
- Latest paper batch timestamp: `2026-06-07T00:00:00Z`.
- All six current paper candidates skipped because the latest closed `4h` bar
  had already been processed.
- No new fills were forced and no alpha verdict changed.

## Monitoring Artifacts

- Slippage-at-risk refreshed from paper runtime decisions:
  `1872` decisions, `640` fills, status `ok`, monitor-only.
- Regime-state refreshed:
  latest decision timestamp `2026-06-07 04:00 UTC`, latest regime
  `high_vol_trending`, `6` candidates, `24` scorecard rows.
- Current status remains `monitor_only_not_activation_approved` and
  `alpha_not_proven`.

## Guardrails

- API keys and `.env*` files remain excluded from staging.
- Generated artifacts are operational evidence only; they do not approve live
  activation or strategy promotion.
