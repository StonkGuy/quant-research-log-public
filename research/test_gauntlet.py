"""Self-test for research/gauntlet.py — plant known bugs, verify each check catches them.

A gauntlet that has never been shown to fail on a bad input is not evidence of anything.
Run: python research/test_gauntlet.py
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gauntlet as G

RNG = np.random.default_rng(7)
FAILS: list[str] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    print(f"  [{'ok  ' if cond else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))
    if not cond:
        FAILS.append(name)


def synth_bars(n_days: int = 800, bars_per_day: int = 60, drift_edge: float = 0.0,
               seed: int = 1) -> tuple[pd.DataFrame, pd.Series]:
    """Minute bars with an optional PLANTED edge: when the first half of the day is up,
    the last bar drifts up by `drift_edge` (fraction). Signal fires at bar -2."""
    rng = np.random.default_rng(seed)
    idx, o, h, l, c = [], [], [], [], []
    sig_ts, sig_val = [], []
    px = 100.0
    start = pd.Timestamp("2016-01-04 14:30", tz="UTC")
    d = 0
    while len([x for x in idx]) < n_days * bars_per_day:
        day0 = start + pd.Timedelta(days=d)
        d += 1
        if day0.dayofweek >= 5:
            continue
        day_px = []
        for b in range(bars_per_day):
            ts = day0 + pd.Timedelta(minutes=b)
            step = rng.normal(0, 3e-4)
            if b == bars_per_day - 1 and drift_edge and day_px:
                morning = day_px[len(day_px) // 2] / day_px[0] - 1.0
                step += drift_edge * np.sign(morning)
            op = px
            px = px * (1 + step)
            idx.append(ts); o.append(op); c.append(px)
            h.append(max(op, px) * (1 + abs(rng.normal(0, 1e-4))))
            l.append(min(op, px) * (1 - abs(rng.normal(0, 1e-4))))
            day_px.append(px)
            if b == bars_per_day - 3:                       # signal bar
                morning = day_px[len(day_px) // 2] / day_px[0] - 1.0
                sig_ts.append(ts); sig_val.append(int(np.sign(morning)) or 1)

    bars = pd.DataFrame({"open": o, "high": h, "low": l, "close": c,
                         "volume": rng.integers(50, 500, len(o))}, index=pd.DatetimeIndex(idx))
    return bars, pd.Series(sig_val, index=pd.DatetimeIndex(sig_ts))


REGIMES = {"a": ("2015-01-01", "2018-01-01"), "b": ("2018-01-01", "2021-01-01"),
           "c": ("2021-01-01", "2030-01-01")}

print("\n1. NEXT-BAR FILL is structural")
bars, sig = synth_bars(200, 60, 0.0)
tr = G.build_trades(bars, sig, "mnq", hold_bars=2)
check("entry_time strictly after signal_time", bool((tr["entry_time"] > tr["signal_time"]).all()))
check("entry price is the NEXT bar's open",
      np.isclose(tr["entry_px"].iloc[0], bars["open"].reindex([tr["entry_time"].iloc[0]]).iloc[0]))

print("\n2. PLANTED EDGE is detected")
bars_e, sig_e = synth_bars(900, 60, drift_edge=8e-4, seed=2)
tr_e = G.build_trades(bars_e, sig_e, "mnq", hold_bars=2)
s_e = G.sharpe(G.daily_pnl(tr_e))
check("edge synth has positive Sharpe", s_e > 1.0, f"sharpe={s_e:.2f}")

print("\n3. PURE NOISE is rejected")
bars_n, sig_n = synth_bars(900, 60, drift_edge=0.0, seed=3)
tr_n = G.build_trades(bars_n, sig_n, "mnq", hold_bars=2)
s_n = G.sharpe(G.daily_pnl(tr_n))
# A zero-edge strategy that pays round-turn cost on every trade is reliably NEGATIVE,
# not near zero. The correct assertion is that it is never significantly positive.
check("noise synth Sharpe is not positive", s_n <= 0, f"sharpe={s_n:.2f}")
# One seed's gross Sharpe is itself a random draw (s.e. of an annualised Sharpe over
# ~3.5y is ~0.5), so a single -1.1 proves nothing. Average across seeds instead.
_gross = []
for _s in range(11, 19):
    _b, _sg = synth_bars(500, 60, drift_edge=0.0, seed=_s)
    _t = G.build_trades(_b, _sg, "mnq", hold_bars=2)
    _gross.append(G.sharpe(G.daily_pnl(_t, cost_mult=0.0)))
_mean_gross = float(np.mean(_gross))
check("noise gross Sharpe is centred on zero across seeds", abs(_mean_gross) < 0.5,
      f"mean={_mean_gross:.2f} over {len(_gross)} seeds, range "
      f"[{min(_gross):.2f}, {max(_gross):.2f}]")
dsr_n = G.deflated_sharpe(G.daily_pnl(tr_n), n_trials=50)
check("noise fails deflated Sharpe", dsr_n["pass"] is False, f"dsr={dsr_n['dsr']}")

print("\n4. MIRROR TEST catches a non-antisymmetric (look-ahead/fill) bug")
mt_ok = G.mirror_test(tr_e)
check("clean trades: gross is antisymmetric", mt_ok["gross_antisymmetric"])
check("clean trades: mirror loses", mt_ok["sharpe_mirror"] < 0, f"mirror={mt_ok['sharpe_mirror']}")
bugged = tr_e.copy()
bugged["gross_ret"] = bugged["gross_ret"].abs()      # the classic 'both sides win' bug
mt_bug = G.mirror_test(bugged)
check("price/return inconsistency detected", mt_bug["price_consistent"] is False,
      f"residual={mt_bug['max_price_return_residual']:.2e}")
check("bugged trades fail mirror check", mt_bug["pass"] is False)

# Antisymmetry under a direction flip is an algebraic identity when returns are
# recomputed from prices — assert it holds, but do not mistake it for a test.
check("antisymmetry holds as an identity on consistent prices",
      G.mirror_test(tr_e)["gross_antisymmetric"] is True)

# The check with real detection power: a book that trades both ways but earns ~all of
# its P&L from the long side has found beta, not alpha.
beta = tr_e.copy()
lng = beta["direction"] > 0
beta.loc[lng, "exit_px"] = beta.loc[lng, "entry_px"] * 1.01     # longs always win
beta.loc[~lng, "exit_px"] = beta.loc[~lng, "entry_px"] * 1.0001  # shorts bleed
beta["gross_ret"] = beta["direction"] * (beta["exit_px"] / beta["entry_px"] - 1.0)
mt_beta = G.mirror_test(beta)
check("one-sided (long-only-beta) P&L is caught", mt_beta["one_sided_pnl"] is True,
      f"long_pnl_share={mt_beta['long_pnl_share']} long_trade_share={mt_beta['long_trade_share']}")
check("one-sided book fails the mirror check", mt_beta["pass"] is False)

print("\n5. OVERLAP AUDIT catches stacked copies (the c434 killer)")
ov_ok = G.overlap_audit(tr_e)
check("non-overlapping book passes", ov_ok["pass"], f"max_concurrent={ov_ok['max_concurrent_any']}")
stacked = pd.concat([tr_e, tr_e.assign(entry_time=tr_e["entry_time"] + pd.Timedelta(minutes=0))])
ov_bad = G.overlap_audit(stacked)
check("stacked duplicate book is caught", ov_bad["pass"] is False,
      f"max_concurrent={ov_bad['max_concurrent_any']}")

print("\n6. COST SENSITIVITY finds the break-even multiple")
cs = G.cost_sensitivity(tr_e)
check("cost curve is monotone decreasing in Sharpe",
      all(cs["curve"][a]["sharpe"] >= cs["curve"][b]["sharpe"]
          for a, b in zip([0, 1, 2, 3], [1, 2, 3, 5])))
tiny = tr_e.copy(); tiny["gross_ret"] *= 0.02                    # edge below cost
cs_tiny = G.cost_sensitivity(tiny)
check("sub-cost edge fails at 1x cost", cs_tiny["pass"] is False,
      f"sharpe@1x={cs_tiny['curve'][1]['sharpe']}")

print("\n7. LEAVE-ONE-OUT catches a one-instrument pooled result")
solo = tr_e.copy()
fake = tr_n.copy(); fake["instrument"] = "cl"
pooled = pd.concat([solo, fake], ignore_index=True)
loo = G.leave_one_out(pooled, by="instrument")
check("dropping the carrying instrument collapses Sharpe",
      loo["sharpe_leaving_out"]["mnq"] < loo["sharpe_leaving_out"]["cl"],
      f"{loo['sharpe_leaving_out']}")

print("\n8. CSCV/PBO separates skill from selection noise")
T = 1200
noise_mat = pd.DataFrame(RNG.normal(0, 1, (T, 24)))
pbo_noise = G.cscv_pbo(noise_mat, n_splits=8)
check("pure-noise config grid has high PBO", pbo_noise["pbo"] > 0.35, f"pbo={pbo_noise['pbo']}")
skill_mat = noise_mat.copy()
skill_mat[0] = skill_mat[0] + 0.25                    # one genuinely good config
pbo_skill = G.cscv_pbo(skill_mat, n_splits=8)
check("grid containing a real edge has lower PBO", pbo_skill["pbo"] < pbo_noise["pbo"],
      f"{pbo_skill['pbo']} < {pbo_noise['pbo']}")

print("\n9. NO-STOP TEST flags a stop-manufactured edge")
tr_stop = G.build_trades(bars_n, sig_n, "mnq", hold_bars=2, stop_frac=0.0005)
ns = G.no_stop_test(tr_stop, tr_n)
check("no-stop check runs and reports both Sharpes",
      ns["sharpe_with_stop"] is not None and ns["sharpe_no_stop"] is not None,
      f"stop={ns['sharpe_with_stop']} free={ns['sharpe_no_stop']}")
check("noise-without-stop correctly fails", ns["pass"] is False or ns["sharpe_no_stop"] <= 0)

print("\n10. REGIME SPLIT requires positivity everywhere")
rs = G.regime_split(tr_e, REGIMES)
check("regime split reports every block", len(rs["blocks"]) == 3)
half = tr_e.copy()
mask = half["exit_time"] < pd.Timestamp("2017-06-01", tz="UTC")
half.loc[mask, "gross_ret"] *= -3.0                   # one bad regime
rs_bad = G.regime_split(half, REGIMES)
check("a negative regime block fails the check", rs_bad["pass"] is False)

print("\n11. FULL RUNNER end-to-end")
res = G.run_gauntlet("synthetic_edge", tr_e, regime_blocks=REGIMES, n_trials=20,
                     trades_no_stop=tr_e, returns_matrix=skill_mat,
                     bars_by_inst={"mnq": bars_e}, min_trades=50)
print(res.report())
check("runner produces a verdict", res.verdict in ("PASS", "FAIL"))
res_n = G.run_gauntlet("synthetic_noise", tr_n, regime_blocks=REGIMES, n_trials=200,
                       returns_matrix=noise_mat, bars_by_inst={"mnq": bars_n}, min_trades=50)
check("noise strategy FAILS the full gauntlet", res_n.verdict == "FAIL",
      f"failed={res_n.failed}")

print("\n" + "=" * 60)
if FAILS:
    print(f"SELF-TEST FAILED: {len(FAILS)} check(s): {FAILS}")
    sys.exit(1)
print("SELF-TEST PASSED — all gauntlet checks behave correctly on planted bugs.")
