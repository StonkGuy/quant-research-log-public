# Live E8 Gap Book — Gauntlet Audit

> **Note added 2026-12-22:** this book was later closed. The notes of 6 August 2026 record that
> the overnight gap signal had decayed to zero, and they list
> gap-fade among the closed families (`SESSION_DIRECTION_PREREG_2026-08-06.md`,
> `SESSION_DIRECTION_FINDINGS_2026-08-06.md`).
> The first warning is in `NEW_LEG_FINDINGS_2026-08-04.md`, section 5. The audit below is
> unchanged.

**Date:** 2026-07-29
**Script:** `research/live_book_gauntlet_audit.py`
**Harness:** `research/gauntlet.py`
**Raw output:** `results/live_audit/gapfade_gauntlet.json`
**Scope:** audits the SIGNAL, reconstructed from `execution/e8_gapfade_strategy.py` on the
CME futures proxies its own self-test uses (mes/gc/cl). It does **not** audit the CFD
wrapper — basis and CFD session differences are unmodelled.

Rationale: the book was validated in 2026-06 (CPCV/PBO, no-stop, fade-vs-continue, LOO) but
never against this harness. Holding live capital to a *lower* standard than new ideas is
backwards.

---

## Verdict: 8 of 9 substantive checks pass. The book is sound.

```
=== GAUNTLET: e8_gapfade_LIVE ===
  [ok  ] tradability      n=3040, 683 trades/yr, 4.7% stopped
  [ok  ] overlap          max_concurrent = 1 per instrument  (no stacking)
  [ok  ] cost_sensitivity break-even at 3x real cost
  [ok  ] mirror           real +1.343 / mirror -2.236, long P&L share 0.58 (balanced)
  [ok  ] no_stop          with-stop +1.343, NO-stop +1.517  -> stop NOT load-bearing
  [ok  ] regime           every block positive
  [ok  ] loo_instrument   worst leave-one-out +1.037
  [ok  ] loo_year         worst leave-one-out +0.975
  [n/a ] pbo              not applicable here (see §3)
  [FAIL] deflated_sharpe  dsr = 0.911 vs 0.95 threshold  (see §4)
```

Per-leg, net of real per-instrument cost:

| leg | n | net bp/trade | Sharpe |
|---|---|---|---|
| mes (SP, gap-fade) | 828 | +6.18 | **+1.38** |
| gc (XAU, gap-continue) | 1109 | +3.22 | +0.90 |
| cl (WTI, gap-fade) | 1103 | +6.58 | +0.70 |

All three legs stand alone. Nothing is carried by one instrument.

## 1. Regime robustness — the strongest result

| block | Sharpe |
|---|---|
| 2022 bear | +1.904 |
| 2023 recovery | +0.494 |
| 2024 | +0.952 |
| 2025–2026 | +1.667 |

Positive in every block including the 2022 bear and the weak 2023. Leave-one-year-out
never drops the book below **+0.975**. This is the check the close family failed outright,
and the gap book passes it cleanly.

## 2. The stop is a risk overlay, not the edge — independently confirmed

`E8_GAPFADE_SPEC.md` (not included in this public copy) claims the 2% stop is wide enough to "almost never bind on a winning
path", citing a no-stop edge of 1.56. This audit reproduces that independently:
**no-stop Sharpe +1.517 vs with-stop +1.343.** Removing the stop *improves* raw Sharpe,
which is exactly what a non-load-bearing protective stop should do. The spec's central
methodological claim holds.

## 3. Why PBO is not applicable (and a harness fix)

The first run reported PBO = 0.746 and flagged it as a failure. That was a
**misapplication**, and using the harness on a real book is what exposed it:

- The 6 "configs" are 3 near-independent legs (cross-leg correlation −0.17 to +0.19) times
  2 near-*duplicate* stop variants (correlation 0.97–1.00). Effectively ~3 configs.
- More fundamentally, **the deployed book does not select a leg.** It runs all three at
  fixed equal-risk weights, decided a priori. PBO tests whether a *selection procedure*
  generalises; a high value here says leg *ranking* is unstable across time, which is true
  and unsurprising, and says nothing about whether the fixed-weight book is overfit.

`gauntlet.cscv_pbo` now computes the effective number of independent configs (eigenvalue
participation ratio) and near-duplicate pairs, and returns `pass: None` with an explanatory
note instead of a spurious failure. The 2026-06 validation used a genuine config menu and
got PBO 10%; that remains the applicable number.

## 4. The one real caveat: the headline Sharpe is an upper bound

Deflated Sharpe is 0.911 at `n_trials=12` — and `n_trials` is a judgement call about how
many configurations the research actually explored. That judgement is load-bearing:

| assumed n_trials | expected max Sharpe under null | DSR |
|---|---|---|
| 5 | 0.555 | 0.969 ✓ |
| 12 | 0.775 | 0.911 |
| 50 | 1.060 | 0.750 |
| **100** | **1.178** | **0.652** |
| 500 | 1.421 | 0.427 |

Observed Sharpe is **1.343**. Given the Era-6/Era-7 search history — a "full cost-honest
search" across instruments, mechanisms, stop widths and thresholds — a realistic trial
count is in the tens to low hundreds, where the selection-adjusted null max (1.06–1.18)
sits uncomfortably close to the observed 1.343.

**This does not say the book is bad.** It passes every substantive robustness check,
including all-regime positivity, which a selection artifact would typically fail. It says:
**treat 1.34 as an upper bound, not an expectation.** Forward performance should be
expected below the backtest, which is consistent with the operator's own live experience
(internal note: live realises ~1/3 of design vol; the earlier loss episode
was tracked as a −2σ regime drawdown).

`gauntlet.deflated_sharpe` now returns the whole `dsr_vs_n_trials` curve plus
`fails_once_trials_exceed`, so this judgement is always visible rather than hidden in one
number.

## 5. Actions

- **No change to the book is indicated.** Signal, sizing and stop all validate.
- **Expectation setting:** plan against a forward Sharpe meaningfully below 1.34.
- **Harness improvements made while auditing** (both now covered by `test_gauntlet.py`):
  PBO informativeness guard; DSR trial-count sensitivity curve.
