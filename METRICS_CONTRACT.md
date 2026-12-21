# Metrics Contract

Version: `2026-03-10.1`

This root copy is the concise project-facing summary of the canonical prop
metrics contract. The implementation lives in `common/metrics_contract.py`,
and the fuller human-readable contract lives in `docs/METRICS_CONTRACT.md`.

New DFME research may not publish control or child-variant metrics from a
separate ad hoc path.

## Required fields

- `trade_count` = number of closed trades
- `win_rate` = winning trades / closed trades
- `avg_win_loss_ratio` = mean(win pnl) / abs(mean(loss pnl))
- `profit_factor` = gross profit / abs(gross loss)
- `trades_per_day` = closed trades / eligible sessions
- `trade_day_frequency` = sessions with at least one trade / eligible sessions
- `best_day_share_pct` = max positive daily pnl / total positive pnl, only if total pnl > 0
- `annual_return` = annualized return from the realized account path
- `sharpe` = annualized Sharpe from the realized account path
- `max_drawdown` = worst peak-to-trough decline on the daily equity curve
- `wrapper_pass_rate` = passed launches / evaluated launches
- `phase1_pass_rate` = passed launches / evaluated launches
- `median_progress_pct` = median progress toward target over the rolling launch set
- `median_progress` = median progress toward target over the rolling launch set
- `median_phase1_progress_pct` = alias of `median_progress_pct`
- `failure_rule_histogram` = frequency table of failure rules across launches
- `metrics_contract_version` = version stamp emitted with every contract summary

## Contract notes

- A closed trade is one grouped `trade_id`, not one ledger leg.
- `eligible sessions` means the full set of timestamp-valid DFME trading
  sessions preserved in the reproduced bar path, including zero-trade days.
- `daily equity curve` means the last marked account balance from each eligible
  session after the same-day-flat rule has been enforced.
- `best_day_share_pct` is undefined when total positive daily pnl is not
  positive. In stored JSON it is serialized as `null`.
- `phase1_pass_rate`, `median_progress`, and `median_phase1_progress_pct` are
  aliases kept for backward compatibility with older DFME memos.

## Single source of truth

The shared implementation lives in `common/metrics_contract.py` and is re-
exported through `prop.metrics`. Any report, control artifact, or redesign
screen that cites DFME control metrics must use that contract.
