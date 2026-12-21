# Pre-registration — regime filter for the canary

Written 2026-08-07 **after** the descriptive diagnosis in `canary_regime_diagnose.py` and
**before** any filtered return was computed. The diagnosis used no return-conditioned
selection: every feature is trailing and lagged one bar.

## The hazard this document exists to control

The request is "2023 and 2025 were bad, classify the regime and strip it out." Done naively
that is selection on the outcome — any filter fitted to remove known-bad years will look
excellent on the sample it was fitted to and carry no information. Three rules prevent it:

1. **The filter may only read ex-ante features**, trailing and lagged. No year labels, no
   return-conditioned cuts.
2. **The threshold is an expanding-window quantile**, computed from data strictly before the
   bar it gates. A full-sample quantile is lookahead: in 2021 nobody knew what the 2020-2026
   33rd percentile of persistence would be.
3. **The claim is judged on 2023-2026, not on the full sample.** The full sample already
   works (Sharpe 0.899) because 2020-2022 carries it. A filter that only sharpens the era
   that already paid is worthless — the whole point is the dead era.

## Feature, fixed now

`persistence` — the trailing 60-bar ratio of momentum-weighted realised return to its
absolute counterpart, as implemented in `canary_regime_diagnose.regime_features`, lagged one
bar. Chosen on three grounds recorded before any filtered return existed:

- Monotone terciles (−0.768 / 0.957 / 1.873) — the only feature that is.
- Strongest bar-level association with next-bar P&L (t = 3.56).
- **Direction holds in both halves** (low/high = 0.52/2.54 first, −2.03/0.70 second).
  `dispersion`, `funding_disp` and `ann_vol` all reverse sign across halves and are
  therefore excluded here, despite two of them looking strong on the full sample.

No other feature is promotable this round. `avg_corr` and `funding_level` also hold
direction in both halves and are reported as secondary references only — combining features
is a second study, not this one.

## Gate

Flat when lagged `persistence` sits below its **expanding 33rd percentile**, full size
otherwise. Expanding window requires ≥ 2 years of history before the gate activates; before
that the book trades unfiltered, so the burn-in cannot be scored as a win.

No parameter here is swept: 33rd percentile because the diagnosis was run in terciles, 60
bars because that is the live crowd window, one-bar lag because that is the live convention.

## Gates (all must hold)

- **G1 — the dead era.** Sharpe over **2023-2026** must improve by ≥ 0.30 against the
  unfiltered book's −0.025, i.e. ≥ +0.275.
- **G2 — significance.** t ≥ 1.5 on 2023-2026 filtered. Carried over from the direct-crowding
  lesson: effect-size gates alone get cleared by noise.
- **G3 — not just sitting out.** Time in market ≥ 50%. A filter that trades 10% of bars has
  not found a regime, it has found a small sample.
- **G4 — no single year carries it.** The filtered book must beat the unfiltered book in at
  least 3 of the 4 years 2023, 2024, 2025, 2026.
- **G5 — the mirror.** Inverting the gate (trade ONLY the bottom tercile) must be **worse**
  than unfiltered. If both the regime and its complement improve things, the gate is
  reducing exposure, not selecting a regime — the same de-risking artifact that killed
  direct crowding.

## Outcomes, mapped in advance

- All pass → candidate. Deployment still needs a walk-forward re-run and a live-cost check;
  no sizing change on this file alone.
- G1 or G2 fails → the filter does not rescue the dead era. Report and close.
- G5 fails → dead regardless of everything else. Falsification outranks gates.

## Not permitted this round

No second feature, no threshold sweep, no change of the 60-bar window, no re-cut of the
tercile boundary, no dropping a year that spoils G4.
