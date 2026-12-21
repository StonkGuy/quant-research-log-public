# Alpha Metrics Contract

Version: `2026-03-13.1`
Decision Timeframe: `4h`
Periods Per Year: `2190`

## Required Metric Keys

- `annual_return`
- `sharpe`
- `max_drawdown`
- `trade_events`
- `cost_2x_sharpe`
- `same_window_delta_sharpe`

## Forward-Proof Thresholds

- Minimum elapsed days: `183.0`
- Minimum trade events: `50`
- Minimum forward Sharpe: `0.75`
- Minimum net return: `0.0`
- Minimum runtime SLO pct: `99.5`
- Maximum reconciliation drift bps: `5.0`
- Maximum drawdown multiplier: `1.25`
