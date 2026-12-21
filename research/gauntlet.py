"""research/gauntlet.py — the reusable overfit-killing harness (Roadmap Tier 5.1).

Every checklist item that has actually killed a result in this repo's ~478 cycles, in one
importable module, so a new idea costs a function call instead of a fresh pile of tmp
scripts.

The checks, and the cycle that bought each one:

  1. overlap_audit        Era 6 / c434 — level-triggered entries booked ~15x overlapping
                          copies of one signal. THE single most expensive artifact found.
  2. next_bar_fill        Era 6 — same-bar fills book information you did not have.
                          Enforced structurally by `build_trades`.
  3. cost_sensitivity     Law 3, c167/c343 — gross edge < RT cost x turnover. Sweep cost,
                          report the break-even multiple.
  4. no_stop_test         Era 7 — a wide stop must not be load-bearing. If the edge dies
                          without the stop, the stop manufactured it.
  5. mirror_test          "fade-vs-continue": the sign-flipped strategy must LOSE by
                          roughly the cost drag. If both signs win, you have a fill or
                          cost bug, not two edges.
  6. regime_split         Appendix B failure mode 5 — one favourable window masquerading
                          as edge. Requires positivity in every regime block.
  7. leave_one_out        c-pooled ML 2026-07-21 — a pooled result that is really one
                          instrument. Drop each unit, re-measure.
  8. cscv_pbo             Bailey/Lopez de Prado CSCV — probability of backtest overfitting
                          across a config grid.
  9. deflated_sharpe      Corrects the observed Sharpe for the number of configs tried
                          and for return non-normality. The honest headline number.
 10. tradability          Density + execution feasibility BEFORE economics (Era 5 lesson).

Conventions
-----------
A `trades` frame is the single interchange format. Required columns:

    instrument   str
    entry_time   tz-aware pd.Timestamp   (bar whose OPEN we fill at)
    exit_time    tz-aware pd.Timestamp
    direction    +1 long / -1 short
    entry_px     float
    exit_px      float

`gross_ret` (signed, cost-free, fraction of notional) is derived, never supplied, so a
caller cannot smuggle in a sign error. Costs are applied by this module from a per-
instrument round-turn bp table, so no caller can quietly book gross P&L as net (Era 6).

Nothing here knows about any particular signal. It only knows what a trade is.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field
from typing import Callable, Iterable, Sequence

import numpy as np
import pandas as pd
from scipy import stats

__all__ = [
    "COST_BP_RT",
    "build_trades",
    "net_returns",
    "daily_pnl",
    "sharpe",
    "overlap_audit",
    "cost_sensitivity",
    "mirror_test",
    "no_stop_test",
    "regime_split",
    "leave_one_out",
    "cscv_pbo",
    "deflated_sharpe",
    "tradability",
    "run_gauntlet",
    "GauntletResult",
]

# --------------------------------------------------------------------------------------
# Cost table — round-turn, in basis points of notional.
# Sourced from research/E8_REAL_COSTS.md (not included in this public copy; operator's live dashboard pull 2026-06-25).
# Futures symbols are mapped to their CFD analogue where the book would actually trade.
# When in doubt the table is deliberately PESSIMISTIC: an idea that only works at the
# optimistic end of the cost range is not an idea.
# --------------------------------------------------------------------------------------
COST_BP_RT: dict[str, float] = {
    # US index (CFD analogues: NSDQ 0.7, DOW 1.3, SP 1.2)
    "mnq": 0.7, "nq": 0.7,
    "mym": 1.3, "ym": 1.3,
    "mes": 1.2, "es": 1.2,
    "m2k": 2.3, "rty": 2.3,      # Russell — priced at the ASX-like wide end
    # Non-US index
    "fdax": 0.7, "fesx": 0.7,
    "ftse": 1.5, "nkd": 1.5,
    # Commodities
    "cl": 2.4, "ng": 2.4, "gc": 1.5, "si": 1.6, "hg": 2.4, "pl": 2.4,
    "zc": 2.4, "zs": 2.4,
    # Rates
    "zb": 1.0, "zn": 1.0,
    # FX futures (CFD FX all-in ~0.5-1.3bp)
    "6e": 0.8, "6j": 0.8,
    # Crypto CFDs are 10-50x indices
    "btc": 10.0, "eth": 16.0,
}
DEFAULT_COST_BP = 2.5   # unknown instrument -> pessimistic


def cost_bp(instrument: str) -> float:
    return COST_BP_RT.get(str(instrument).lower(), DEFAULT_COST_BP)


# --------------------------------------------------------------------------------------
# Trade construction — the only sanctioned way to make a trades frame.
# --------------------------------------------------------------------------------------
def build_trades(
    bars: pd.DataFrame,
    signals: pd.Series,
    instrument: str,
    hold_bars: int | None = None,
    exit_times: pd.Series | None = None,
    stop_frac: float | None = None,
    take_frac: float | None = None,
) -> pd.DataFrame:
    """Turn a signal series into trades with a NEXT-BAR fill, structurally.

    `signals` is indexed by SIGNAL BAR timestamp with values in {-1, 0, +1}. The signal
    bar is the last bar whose information the signal may use; the fill happens at the
    OPEN of the following bar. This makes same-bar look-ahead impossible by construction.

    Exactly one of `hold_bars` or `exit_times` must be given.
    `stop_frac`, if given, exits intrabar at entry_px * (1 -/+ stop_frac) using the bar's
    low/high — conservatively assumed to trigger before any favourable excursion.
    `take_frac` is the mirror image, an intrabar profit target. When a single bar's range
    touches BOTH levels the stop is taken, because 1m bars cannot say which came first and
    the pessimistic reading is the only one that cannot flatter the result. Without this,
    a win-rate/reward-ratio shape cannot be expressed at all, and that shape is the thing
    prop-firm daily profit caps actually reward.
    """
    if (hold_bars is None) == (exit_times is None):
        raise ValueError("give exactly one of hold_bars / exit_times")

    bars = bars.sort_index()
    idx = bars.index
    pos = {t: i for i, t in enumerate(idx)}

    live = signals[signals != 0]
    rows = []
    for sig_ts, side in live.items():
        i = pos.get(sig_ts)
        if i is None or i + 1 >= len(idx):
            continue
        entry_i = i + 1                      # <-- next-bar fill, non-negotiable
        entry_ts = idx[entry_i]
        entry_px = float(bars["open"].iloc[entry_i])

        if hold_bars is not None:
            exit_i = min(entry_i + hold_bars, len(idx) - 1)
        else:
            target = exit_times.get(sig_ts)
            if target is None:
                continue
            # idx is tz-aware; use the index's own searchsorted so the comparison stays
            # timezone-correct rather than silently dropping the tz via np.datetime64.
            exit_i = int(idx.searchsorted(target))
            exit_i = min(max(exit_i, entry_i + 1), len(idx) - 1)
        if exit_i <= entry_i:
            continue

        exit_ts = idx[exit_i]
        exit_px = float(bars["close"].iloc[exit_i])
        stopped = False

        if stop_frac is not None or take_frac is not None:
            seg = bars.iloc[entry_i : exit_i + 1]
            stop_ts = take_ts = None
            stop_px = take_px = float("nan")

            if stop_frac is not None:
                stop_px = entry_px * (1.0 - side * stop_frac)
                hit = (seg.index[seg["low"] <= stop_px] if side > 0
                       else seg.index[seg["high"] >= stop_px])
                stop_ts = hit[0] if len(hit) else None

            if take_frac is not None:
                take_px = entry_px * (1.0 + side * take_frac)
                hit = (seg.index[seg["high"] >= take_px] if side > 0
                       else seg.index[seg["low"] <= take_px])
                take_ts = hit[0] if len(hit) else None

            # Same bar touching both resolves to the stop: a 1m bar does not order its
            # own high and low, so the pessimistic branch is the only honest one.
            if stop_ts is not None and (take_ts is None or stop_ts <= take_ts):
                exit_ts, exit_px, stopped = stop_ts, stop_px, True
            elif take_ts is not None:
                exit_ts, exit_px = take_ts, take_px

        rows.append(
            dict(
                instrument=instrument,
                signal_time=sig_ts,
                entry_time=entry_ts,
                exit_time=exit_ts,
                direction=int(side),
                entry_px=entry_px,
                exit_px=exit_px,
                stopped=stopped,
            )
        )

    if not rows:
        return pd.DataFrame(
            columns=["instrument", "signal_time", "entry_time", "exit_time",
                     "direction", "entry_px", "exit_px", "stopped", "gross_ret"]
        )

    tr = pd.DataFrame(rows)
    tr["gross_ret"] = tr["direction"] * (tr["exit_px"] / tr["entry_px"] - 1.0)
    return tr


def net_returns(trades: pd.DataFrame, cost_mult: float = 1.0) -> pd.Series:
    """Per-trade return net of round-turn cost. `cost_mult` scales the whole cost table."""
    if trades.empty:
        return pd.Series(dtype=float)
    c = trades["instrument"].map(lambda s: cost_bp(s) * 1e-4) * cost_mult
    return trades["gross_ret"] - c


def daily_pnl(trades: pd.DataFrame, cost_mult: float = 1.0) -> pd.Series:
    """Sum net trade returns onto calendar days (UTC). Days with no trade are 0, so the
    Sharpe is a real per-day Sharpe and cannot be inflated by dropping flat days."""
    if trades.empty:
        return pd.Series(dtype=float)
    r = net_returns(trades, cost_mult)
    day = trades["exit_time"].dt.tz_convert("UTC").dt.normalize()
    s = r.groupby(day).sum()
    full = pd.date_range(s.index.min(), s.index.max(), freq="D", tz="UTC")
    s = s.reindex(full, fill_value=0.0)
    return s[s.index.dayofweek < 5]          # drop weekends; CME is shut


def sharpe(daily: pd.Series, ann: int = 252) -> float:
    if len(daily) < 2 or daily.std(ddof=1) == 0:
        return 0.0
    return float(daily.mean() / daily.std(ddof=1) * math.sqrt(ann))


# --------------------------------------------------------------------------------------
# Check 1 — overlap audit (the c434 killer)
# --------------------------------------------------------------------------------------
def overlap_audit(trades: pd.DataFrame) -> dict:
    """Max and mean concurrent open positions per instrument.

    A book that claims one position per session but shows max_concurrent > 1 is booking
    correlated copies of the same signal and its Sharpe is inflated by ~sqrt(copies).
    """
    out = {}
    for inst, g in trades.groupby("instrument"):
        events = [(t, +1) for t in g["entry_time"]] + [(t, -1) for t in g["exit_time"]]
        events.sort(key=lambda x: (x[0], -x[1]))
        cur = mx = 0
        area = 0.0
        prev = None
        for t, d in events:
            if prev is not None and cur > 0:
                area += cur * (t - prev).total_seconds()
            cur += d
            mx = max(mx, cur)
            prev = t
        span = (g["exit_time"].max() - g["entry_time"].min()).total_seconds() or 1.0
        out[inst] = {"n_trades": int(len(g)), "max_concurrent": int(mx),
                     "mean_concurrent_when_open": round(area / span, 3)}
    worst = max((v["max_concurrent"] for v in out.values()), default=0)
    return {"per_instrument": out, "max_concurrent_any": worst, "pass": worst <= 1}


# --------------------------------------------------------------------------------------
# Check 3 — cost sensitivity
# --------------------------------------------------------------------------------------
def cost_sensitivity(trades: pd.DataFrame, mults: Sequence[float] = (0, 1, 2, 3, 5)) -> dict:
    curve = {}
    for m in mults:
        d = daily_pnl(trades, cost_mult=m)
        curve[m] = {"sharpe": round(sharpe(d), 3), "total_ret": round(float(d.sum()), 5)}
    # break-even cost multiple: highest m still Sharpe-positive
    be = 0.0
    for m in sorted(mults):
        if curve[m]["sharpe"] > 0:
            be = m
    return {"curve": curve, "breakeven_cost_multiple": be, "pass": curve.get(1, {}).get("sharpe", 0) > 0}


# --------------------------------------------------------------------------------------
# Check 5 — mirror test
# --------------------------------------------------------------------------------------
def mirror_test(trades: pd.DataFrame) -> dict:
    """Sign-flip every trade. The mirror must lose roughly the two-way cost drag.

    Two distinct bugs are caught here, and the second is why the mirror is recomputed
    from PRICES rather than by negating the stored `gross_ret`:

      * price_consistent=False — the stored `gross_ret` does not equal
        direction * (exit_px/entry_px - 1). Something wrote a return the prices do not
        support (abs(), a stop applied to the return but not the price, a re-signed leg).
        Negating a stored column would preserve antisymmetry and hide this entirely.
      * mirror also profitable — gross P&L is not zero-sum across the flip, i.e. a fill
        or cost asymmetry. The classic 'both directions win' tell.
    """
    recomputed = trades["direction"] * (trades["exit_px"] / trades["entry_px"] - 1.0)
    resid = float((recomputed - trades["gross_ret"]).abs().max()) if len(trades) else 0.0
    price_consistent = resid < 1e-9

    mir = trades.copy()
    mir["direction"] = -mir["direction"]
    # recompute from prices — never negate the stored column
    mir["gross_ret"] = mir["direction"] * (mir["exit_px"] / mir["entry_px"] - 1.0)

    s_real = sharpe(daily_pnl(trades))
    s_mir = sharpe(daily_pnl(mir))
    g_real = float(recomputed.sum())
    g_mir = float(mir["gross_ret"].sum())

    # Long/short decomposition. Antisymmetry of gross P&L under a direction flip is an
    # algebraic IDENTITY once returns are recomputed from one (entry_px, exit_px) pair —
    # it is a sanity assertion, not a test with detection power. The decomposition below
    # is the part that can actually fail: a book whose P&L is ~all long in an instrument
    # with a secular uptrend has found beta, not alpha (Appendix B failure mode 5).
    longs = trades[trades["direction"] > 0]
    shorts = trades[trades["direction"] < 0]
    g_long, g_short = float(longs["gross_ret"].sum()), float(shorts["gross_ret"].sum())
    tot = abs(g_long) + abs(g_short)
    long_share = (g_long / (g_long + g_short)) if (g_long + g_short) else None
    n_long_share = len(longs) / len(trades) if len(trades) else None
    one_sided = bool(
        long_share is not None and (long_share > 0.90 or long_share < -0.90)
        and n_long_share is not None and 0.25 < n_long_share < 0.75
    )
    return {
        "sharpe_real": round(s_real, 3),
        "sharpe_mirror": round(s_mir, 3),
        "gross_sum_real": round(g_real, 6),
        "gross_sum_mirror": round(g_mir, 6),
        "max_price_return_residual": resid,
        "price_consistent": price_consistent,
        "gross_antisymmetric": bool(abs(g_real + g_mir) < 1e-9),  # identity; sanity only
        "gross_long": round(g_long, 6),
        "gross_short": round(g_short, 6),
        "long_pnl_share": round(long_share, 3) if long_share is not None else None,
        "long_trade_share": round(n_long_share, 3) if n_long_share is not None else None,
        "one_sided_pnl": one_sided,
        "pass": bool(price_consistent and s_mir < 0 and not one_sided),
    }


# --------------------------------------------------------------------------------------
# Check 4 — no-stop test
# --------------------------------------------------------------------------------------
def no_stop_test(trades_with_stop: pd.DataFrame, trades_no_stop: pd.DataFrame) -> dict:
    """The stop must be protective, not generative. Edge should survive its removal."""
    s_stop = sharpe(daily_pnl(trades_with_stop))
    s_free = sharpe(daily_pnl(trades_no_stop))
    return {
        "sharpe_with_stop": round(s_stop, 3),
        "sharpe_no_stop": round(s_free, 3),
        "stop_is_load_bearing": bool(s_free <= 0 < s_stop),
        "pass": bool(s_free > 0),
    }


# --------------------------------------------------------------------------------------
# Check 6 — regime split
# --------------------------------------------------------------------------------------
def regime_split(trades: pd.DataFrame, blocks: dict[str, tuple[str, str]]) -> dict:
    out = {}
    et = trades["exit_time"]
    for name, (lo, hi) in blocks.items():
        m = (et >= pd.Timestamp(lo, tz="UTC")) & (et < pd.Timestamp(hi, tz="UTC"))
        sub = trades[m]
        d = daily_pnl(sub)
        out[name] = {
            "n_trades": int(len(sub)),
            "sharpe": round(sharpe(d), 3),
            "total_ret": round(float(d.sum()), 5),
        }
    sharpes = [v["sharpe"] for v in out.values() if v["n_trades"] > 0]
    return {
        "blocks": out,
        "all_positive": bool(sharpes and all(s > 0 for s in sharpes)),
        "pass": bool(sharpes and all(s > 0 for s in sharpes)),
    }


# --------------------------------------------------------------------------------------
# Check 7 — leave-one-out
# --------------------------------------------------------------------------------------
def leave_one_out(trades: pd.DataFrame, by: str = "instrument") -> dict:
    """Drop each unit in turn. A pooled edge that collapses when one unit leaves was never
    pooled — it was that unit (the 2026-07-21 pooled-ML lesson)."""
    full = sharpe(daily_pnl(trades))
    out = {}
    if by == "year":
        key = trades["exit_time"].dt.year.astype(str)
    else:
        key = trades[by]
    units = sorted(key.unique())
    if len(units) < 2:
        # Leaving out the only unit leaves nothing. Not applicable, not a failure.
        return {"sharpe_full": round(full, 3), "n_units": len(units),
                "note": f"only one {by} — LOO not applicable", "pass": None}
    for u in sorted(key.unique()):
        sub = trades[key != u]
        out[str(u)] = round(sharpe(daily_pnl(sub)), 3)
    worst = min(out.values()) if out else 0.0
    # also the standalone contribution of each unit
    solo = {str(u): round(sharpe(daily_pnl(trades[key == u])), 3) for u in sorted(key.unique())}
    return {
        "sharpe_full": round(full, 3),
        "sharpe_leaving_out": out,
        "sharpe_solo": solo,
        "worst_loo": round(worst, 3),
        "concentration_ratio": round((full - worst) / full, 3) if full else None,
        "pass": bool(worst > 0),
    }


# --------------------------------------------------------------------------------------
# Check 8 — CSCV / PBO
# --------------------------------------------------------------------------------------
def cscv_pbo(returns_matrix: pd.DataFrame, n_splits: int = 10) -> dict:
    """Probability of Backtest Overfitting (Bailey, Borwein, Lopez de Prado, Zhu 2014).

    `returns_matrix`: rows = time, columns = candidate configurations, values = per-period
    returns. Splits time into `n_splits` blocks, forms every half/half combination, picks
    the in-sample winner and records its out-of-sample rank. PBO = P(OOS rank below median).

    PBO > 0.5 means the selection procedure is worse than random: the config you would
    have chosen underperforms the median out of sample.
    """
    R = returns_matrix.dropna(axis=1, how="all").fillna(0.0)
    T, N = R.shape
    if N < 2 or T < n_splits * 2:
        return {"pbo": None, "n_configs": N, "note": "too few configs/observations", "pass": None}
    if n_splits % 2:
        n_splits -= 1

    # PBO measures whether a SELECTION PROCEDURE over a config menu generalises. It is
    # meaningless when the columns are not a menu you actually selected from — e.g. legs of
    # a fixed-weight book, or near-duplicate variants. Detect and flag both, so a high PBO
    # is not mistaken for evidence that a fixed-weight book is overfit.
    C = np.corrcoef(R.values, rowvar=False)
    iu = np.triu_indices(N, 1)
    off = C[iu] if N > 1 else np.array([0.0])
    dup_pairs = int((np.abs(off) > 0.95).sum())
    # effective number of independent configs (participation ratio of the corr eigenvalues)
    ev = np.linalg.eigvalsh(np.nan_to_num(C, nan=0.0))
    ev = np.clip(ev, 0, None)
    n_eff = float(ev.sum() ** 2 / (ev**2).sum()) if (ev**2).sum() > 0 else float(N)

    blocks = np.array_split(np.arange(T), n_splits)
    logits = []
    for combo in itertools.combinations(range(n_splits), n_splits // 2):
        tr_idx = np.concatenate([blocks[i] for i in combo])
        te_idx = np.concatenate([blocks[i] for i in range(n_splits) if i not in combo])
        tr, te = R.values[tr_idx], R.values[te_idx]
        with np.errstate(invalid="ignore", divide="ignore"):
            s_tr = np.nan_to_num(tr.mean(0) / tr.std(0, ddof=1))
            s_te = np.nan_to_num(te.mean(0) / te.std(0, ddof=1))
        best = int(np.argmax(s_tr))
        rank = float(stats.rankdata(s_te)[best] / (N + 1))
        rank = min(max(rank, 1e-6), 1 - 1e-6)
        logits.append(math.log(rank / (1 - rank)))

    logits = np.asarray(logits)
    pbo = float((logits <= 0).mean())
    # A menu with few EFFECTIVELY independent configs cannot support a meaningful PBO.
    informative = bool(n_eff >= 4 and dup_pairs == 0)
    out = {
        "pbo": round(pbo, 4),
        "n_configs": N,
        "n_effective_configs": round(n_eff, 2),
        "near_duplicate_pairs": dup_pairs,
        "n_combinations": len(logits),
        "median_logit": round(float(np.median(logits)), 3),
        "informative": informative,
        "pass": bool(pbo < 0.30),
    }
    if not informative:
        out["note"] = (
            f"PBO is WEAKLY INFORMATIVE here: {n_eff:.1f} effectively independent configs "
            f"({dup_pairs} near-duplicate pairs). PBO tests a selection procedure; if these "
            f"columns are legs of a fixed-weight book rather than a menu you chose from, a "
            f"high value says leg RANKING is unstable, not that the book is overfit."
        )
        out["pass"] = None          # n/a rather than a spurious failure
    return out


# --------------------------------------------------------------------------------------
# Check 9 — deflated Sharpe
# --------------------------------------------------------------------------------------
def deflated_sharpe(daily: pd.Series, n_trials: int, ann: int = 252,
                    sr_std: float | None = None) -> dict:
    """Deflated Sharpe Ratio (Bailey & Lopez de Prado 2014).

    Corrects the observed Sharpe for (a) how many configurations were tried and (b) the
    skew/kurtosis of the return stream. Answers: given that I searched `n_trials` configs,
    what is the probability this Sharpe is genuinely > 0?
    """
    r = daily.dropna().values
    T = len(r)
    if T < 20 or r.std(ddof=1) == 0:
        return {"dsr": None, "note": "insufficient data", "pass": None}

    sr = r.mean() / r.std(ddof=1)                     # per-period
    g1 = float(stats.skew(r))
    g2 = float(stats.kurtosis(r, fisher=False))
    n = max(int(n_trials), 1)

    # Expected MAX Sharpe under the null of n independent zero-skill trials.
    # The bracket is a z-score, so it must be scaled by the sampling standard deviation
    # of the Sharpe estimator to land in per-period Sharpe units. `sr_std` is that
    # dispersion: pass the observed std of per-period Sharpes across the trials actually
    # run when you have it; otherwise the estimator's own s.e. ~ 1/sqrt(T-1) is used.
    # (Omitting this scale factor compares a z-score against a Sharpe and makes the DSR
    # meaningless — it read 0.0 even for a planted, obviously-real edge.)
    e = 0.5772156649
    if n > 1:
        z1 = stats.norm.ppf(1 - 1.0 / n)
        z2 = stats.norm.ppf(1 - 1.0 / (n * math.e))
        sr_std = 1.0 / math.sqrt(T - 1) if sr_std is None else float(sr_std)
        sr0 = sr_std * ((1 - e) * z1 + e * z2)
    else:
        sr0 = 0.0

    var_term = 1 - g1 * sr + (g2 - 1) / 4.0 * sr**2
    gaussian_valid = var_term > 0
    denom = math.sqrt(max(var_term, 1e-12))
    dsr = float(stats.norm.cdf((sr - sr0) * math.sqrt(T - 1) / denom))

    # The DSR is only as honest as `n_trials`, which is a judgement call about how many
    # configurations the research actually explored — and it is usually under-reported.
    # Report the whole curve so a reader can see how load-bearing that judgement is
    # instead of taking one number on trust.
    curve = {}
    for n_alt in (1, 5, 10, 25, 50, 100, 250, 500):
        z1a = stats.norm.ppf(1 - 1.0 / n_alt) if n_alt > 1 else 0.0
        z2a = stats.norm.ppf(1 - 1.0 / (n_alt * math.e)) if n_alt > 1 else 0.0
        s0a = (1.0 / math.sqrt(T - 1) if sr_std is None else float(sr_std)) * \
              ((1 - e) * z1a + e * z2a) if n_alt > 1 else 0.0
        curve[n_alt] = round(float(stats.norm.cdf((sr - s0a) * math.sqrt(T - 1) / denom)), 4)
    # smallest trial count at which the result would no longer clear 0.95
    breaks_at = next((n for n, v in curve.items() if v <= 0.95), None)

    return {
        "sharpe_ann": round(sr * math.sqrt(ann), 3),
        "n_trials": n,
        "expected_max_sharpe_null_ann": round(sr0 * math.sqrt(ann), 3),
        "skew": round(g1, 3),
        "kurtosis": round(g2, 3),
        # False => per-period Sharpe is so large the DSR's Gaussian approximation has
        # broken down (only happens on synthetic data); treat the number as indicative.
        "gaussian_valid": bool(gaussian_valid),
        "dsr": round(dsr, 4),
        "dsr_vs_n_trials": curve,
        "fails_once_trials_exceed": breaks_at,
        "pass": bool(dsr > 0.95),
    }


# --------------------------------------------------------------------------------------
# Check 10 — tradability / density
# --------------------------------------------------------------------------------------
def tradability(trades: pd.DataFrame, bars_by_inst: dict[str, pd.DataFrame] | None = None,
                min_trades: int = 100) -> dict:
    """Density and execution feasibility, checked BEFORE economics (Era 5 lesson)."""
    if trades.empty:
        return {"n_trades": 0, "pass": False, "note": "no trades"}
    span_days = (trades["exit_time"].max() - trades["entry_time"].min()).days or 1
    hold = (trades["exit_time"] - trades["entry_time"]).dt.total_seconds() / 60.0
    out = {
        "n_trades": int(len(trades)),
        "trades_per_year": round(len(trades) / (span_days / 365.25), 1),
        "median_hold_min": round(float(hold.median()), 1),
        "pct_overnight": round(float((hold > 16 * 60).mean()), 4),
    }
    if bars_by_inst:
        vols = []
        for inst, g in trades.groupby("instrument"):
            b = bars_by_inst.get(inst)
            if b is None:
                continue
            v = b["volume"].reindex(g["entry_time"]).dropna()
            if len(v):
                vols.append((inst, float(v.median())))
        out["entry_bar_median_volume"] = dict(vols)
        out["thin_entry_bars"] = [i for i, v in vols if v < 5]
    out["pass"] = bool(out["n_trades"] >= min_trades and not out.get("thin_entry_bars"))
    return out


# --------------------------------------------------------------------------------------
# Runner
# --------------------------------------------------------------------------------------
@dataclass
class GauntletResult:
    name: str
    checks: dict = field(default_factory=dict)

    @property
    def passed(self) -> list[str]:
        return [k for k, v in self.checks.items() if v.get("pass") is True]

    @property
    def failed(self) -> list[str]:
        return [k for k, v in self.checks.items() if v.get("pass") is False]

    @property
    def verdict(self) -> str:
        return "PASS" if not self.failed else "FAIL"

    def report(self) -> str:
        lines = [f"=== GAUNTLET: {self.name} — {self.verdict} ===",
                 f"passed {len(self.passed)}/{len(self.passed)+len(self.failed)}: "
                 f"{', '.join(self.passed) or 'none'}"]
        if self.failed:
            lines.append(f"FAILED: {', '.join(self.failed)}")
        for k, v in self.checks.items():
            flag = {True: "ok  ", False: "FAIL", None: "n/a "}[v.get("pass")]
            lines.append(f"  [{flag}] {k}: " + _brief(v))
        return "\n".join(lines)


def _brief(d: dict) -> str:
    keys = ("sharpe", "sharpe_full", "sharpe_real", "sharpe_no_stop", "pbo", "dsr",
            "max_concurrent_any", "breakeven_cost_multiple", "worst_loo", "n_trades",
            "all_positive", "trades_per_year")
    parts = [f"{k}={d[k]}" for k in keys if k in d and d[k] is not None]
    return ", ".join(parts) if parts else "-"


def run_gauntlet(
    name: str,
    trades: pd.DataFrame,
    *,
    regime_blocks: dict[str, tuple[str, str]],
    n_trials: int,
    trades_no_stop: pd.DataFrame | None = None,
    returns_matrix: pd.DataFrame | None = None,
    bars_by_inst: dict[str, pd.DataFrame] | None = None,
    loo_by: Iterable[str] = ("instrument", "year"),
    min_trades: int = 100,
) -> GauntletResult:
    """Run every applicable check. A result is only quotable if `.verdict == 'PASS'`."""
    checks: dict[str, dict] = {}
    checks["tradability"] = tradability(trades, bars_by_inst, min_trades)
    checks["overlap"] = overlap_audit(trades)
    checks["cost_sensitivity"] = cost_sensitivity(trades)
    checks["mirror"] = mirror_test(trades)
    if trades_no_stop is not None:
        checks["no_stop"] = no_stop_test(trades, trades_no_stop)
    checks["regime"] = regime_split(trades, regime_blocks)
    for by in loo_by:
        checks[f"loo_{by}"] = leave_one_out(trades, by=by)
    if returns_matrix is not None:
        checks["pbo"] = cscv_pbo(returns_matrix)
    checks["deflated_sharpe"] = deflated_sharpe(daily_pnl(trades), n_trials)
    return GauntletResult(name, checks)
