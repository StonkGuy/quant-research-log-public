# Metrics Contract

Version: `2026-03-10.1`

This is the single allowed prop-lane metrics contract. New control, redesign,
and wrapper memos must compute these fields through the shared implementation in
`common/metrics_contract.py` (not included in this public copy).

## Required fields

- `trade_count` = number of closed trades
- `win_rate` = winning trades / closed trades
- `avg_win_loss_ratio` = mean(win pnl) / abs(mean(loss pnl))
- `profit_factor` = gross profit / abs(gross loss)
- `trades_per_day` = closed trades / eligible sessions
- `trade_day_frequency` = trade days / eligible sessions
- `best_day_share_pct` = max positive daily pnl / total positive daily pnl, only when total positive pnl > 0
- `annual_return` = annualized return from the realized account path
- `sharpe` = annualized Sharpe from the realized account path
- `max_drawdown` = worst peak-to-trough decline on the daily equity curve
- `wrapper_pass_rate` = passed launches / evaluated launches for the named wrapper
- `phase1_pass_rate` = alias of `wrapper_pass_rate` for backwards compatibility
- `median_progress_pct` = median progress toward the wrapper objective over all launches
- `median_progress` = alias of `median_progress_pct` for backwards compatibility
- `median_phase1_progress_pct` = alias of `median_progress_pct` for backwards compatibility
- `failure_rule_histogram` = frequency table of `failure_rule` values across the launch scan

## Definitions

- `profit_factor = gross_profit / abs(gross_loss)`
- `eligible sessions` = all timestamp-valid DFME sessions, including zero-trade days
- `trade_day_frequency = trade_days / eligible_days`
- `path_exhausted` = the data ended before the wrapper objective was hit and without a disqualifying breach
- `best_day_share_pct = max(positive_daily_pnl) / sum(positive_daily_pnl)` when `sum(positive_daily_pnl) > 0`, else `null`
- `daily equity curve` = end-of-session balance after same-day flattening

## Governance

- Metric code lives in one place only.
- Any memo using older ad hoc metrics is archived context only.
- Every new prop artifact must stamp `metrics_contract_version`.
