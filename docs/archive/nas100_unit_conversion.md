# NAS100 Unit Conversion

Cycle 79 uses the OANDA `NAS100_USD` CFD unit sizing contract from the active prompt.

Working rule:

```text
dollar_risk = account_balance * f
stop_distance_points = abs(entry_price - stop_price)
units = round(dollar_risk / stop_distance_points)
```

Interpretation:

- `f` is the risk fraction for the track or backtest row.
- `stop_distance_points` is measured in NAS100 index points.
- `units` is the OANDA order size submitted on `NAS100_USD`.
- Realized P&L is computed as:

```text
pnl_usd = direction * (exit_price - entry_price) * units
```

Cycle 79 does not add a separate commission layer on top of OANDA CFD fills. The explicit execution cost is the bid/ask spread, modeled directly in the backtest and recorded in live scanner logs.
