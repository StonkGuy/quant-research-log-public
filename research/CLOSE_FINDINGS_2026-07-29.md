# "The Close" — Findings (Roadmap Tier 4.1)

**Date:** 2026-07-29
**Pre-registration:** `research/CLOSE_PREREG_2026-07-29.md` (written before any statistic was computed)
**Scripts:** `research/close_descriptive_map.py`, `close_artifact_discrimination.py`,
`close_reversal_gauntlet.py`, `close_recent_seam_check.py`
**Harness:** `research/gauntlet.py` (new, Tier 5.1) + `research/test_gauntlet.py`
**Raw output:** `results/close_research/`

---

## Verdict

**The close family is CLOSED. Blocker: cost wall + regime instability.**

The pre-registered kill rule fires. The family does not produce a deployable book, and
the ledger entry below records the conditions under which it could legitimately reopen.

One genuinely new observation survived every data-integrity check and is recorded as a
**WATCH item, explicitly not a result** (§4). It is not tradeable on current evidence and
must not be deployed.

---

## 1. H1 (close continuation) — dead

Trading *with* the day's move into the close, on 11 years of Dow and 2019+ Nasdaq/S&P/
Russell micros, anchored to the 16:00 ET cash close:

| set | W=15 | W=30 | W=60 |
|---|---|---|---|
| index complex, mean gross | −0.70 bp | −0.62 bp | +0.35 bp |
| |t|>2 cells | 2 of 15 | — | — |
| sign-consistency | 27% positive | | |

MOC continuation is not present. This was the primary hypothesis and it is rejected.

## 2. H2 (close reversal) — real-ish, but fails the pre-registered tests

The sign of the failure was informative: at W=15/30, 8 of 10 index cells were negative,
i.e. weak *reversal*. That is the admissible H2, so it was tested properly.

**It is not bid-ask bounce.** My first hypothesis was that `cond` and `fwd` share the pivot
price, so Roll (1984) bounce would manufacture negative correlation scaling with the
spread — and the apparent effect did order with spread (M2K 2.3bp widest, MNQ 0.7bp
tightest and flat). That hypothesis was **wrong**, and the data said so:

| treatment mean, continuation gross | value |
|---|---|
| shared endpoint (original) | −0.764 bp |
| endpoints separated by 5 min | −0.692 bp |
| bounce-free 5-min average pricing | −0.685 bp |

Only ~10% of the effect was microstructure noise. Spread-scaling was suggestive but not
significant (slope +0.59 bp per bp of cost, p=0.15, n=10).

**And the control group is clean.** Non-auction instruments (CL, NG, GC, ZB, ZN, 6E, 6J)
show +0.035 bp against the index complex's −0.76 bp. F2 holds on full history.

**But the pre-registered gauntlet fails 5 of 9 checks:**

```
=== GAUNTLET: close_reversal_index_W15 — FAIL ===
  [ok  ] tradability      n=6434, 562 trades/yr
  [ok  ] overlap          max_concurrent=1
  [FAIL] cost_sensitivity breakeven_cost_multiple=0
  [ok  ] mirror           price-consistent, mirror loses, not one-sided
  [FAIL] regime           all_positive=False
  [FAIL] loo_instrument   worst_loo=-0.735
  [FAIL] loo_year         worst_loo=-0.762
  [ok  ] pbo              0.0754
  [FAIL] deflated_sharpe  dsr=0.0
```

Pooled net Sharpe over the full 11 years is **−0.637**. Net per-trade is negative at every
window. PBO passing (0.075) is not a rescue — a low PBO on a uniformly losing config grid
just means the grid is consistently bad.

**F4 (regime sign stability) is the decisive failure.** Gross bp by era:

| era | n | gross bp | t |
|---|---|---|---|
| 2015–2019 pre-covid | 1387 | +0.08 | +0.19 |
| 2020–2021 covid/QE | 989 | **−1.42** | −1.22 |
| 2022–2024 hiking | 2699 | +0.45 | +1.13 |
| 2025–2026 recent | 1359 | **+1.98** | +3.57 |

The sign flips. Per the pre-registration this is regime luck, not mechanism.

## 3. The cost wall

Even taking the effect at face value, it does not clear cost on full history:

| sym | cost bp RT | W15 gross | W15 net | W30 gross | W30 net |
|---|---|---|---|---|---|
| mnq | 0.7 | −0.281 | −0.981 | +1.061 | +0.361 |
| mes | 1.2 | +1.397 | +0.197 | +1.388 | +0.188 |
| m2k | 2.3 | +1.290 | −1.010 | +1.480 | −0.820 |
| ym | 1.3 | +0.173 | −1.127 | +0.232 | −1.068 |

The cruelty is structural: the instruments where the effect is largest (M2K) are the ones
where cost is largest. This is Appendix B failure mode 2, for the *n*th time.

## 3b. The strongest cell, killed explicitly

A pooled average can bury a good cell, so the best one was given its own hearing. Over
**full history** (not a recent slice), MNQ+MES at W=30 is the only net-positive
configuration: gross 1.168 bp against a blended 0.86 bp cost.

```
mnq+mes, W=30, reversal, full history
  n=2590   net_bp=+0.305   sd=32.0bp   t=+0.48   p=0.628   net Sharpe=+0.160
  regime net bp:  +1.494 / +1.169 / -0.632 / +1.032   (sign flips again)
  GAUNTLET FAIL 3/8 — regime, loo_year, deflated_sharpe (dsr=0.06)
```

Net-positive by point estimate, **statistically indistinguishable from zero** (p=0.63),
and it is 1 of 24 cells examined. This is the family's best case and it is not evidence.

## 4. WATCH item — a post-2023 change in close behaviour (NOT a result)

The effect is entirely recent, and this survived every data-integrity check I could think of:

- **Not the stitch.** `ym` is concatenated from two separate Databento pulls at the exact
  2024/2025 boundary where the effect turns on. Dropping `ym` entirely *keeps* it:
  +2.204 bp, t=+3.44 (vs +1.978, t=+3.57 with it).
- **Not bar coverage.** 383–386 bars/session and 60s spacing in every year 2015→2026,
  stable across the boundary. 96.6% of sessions have a bar at exactly 16:00 and **100%
  have all 16 bars in the final 15 minutes**. (An apparent "last bar is 6 min early" was a
  3.4% tail of half-day sessions — p99 = 181 min, the 13:00 ET early closes. None of them
  are in the recent MNQ/MES sample.)
- **Not one instrument.** Recent W=15 gross: MNQ +2.05, MES +2.60, M2K +1.97, YM +1.15 —
  all positive.

**Why it is nonetheless not a result:**

1. It is a **post-hoc subsample**, selected because it looked good. The pre-registered F4
   test it emerged from is a test it *failed*.
2. **F2 breaks in this slice.** The control group is also positive in the same period
   (+0.752 bp, t=+2.28 at W=15), and the independent reproduction (§4b) found crude oil
   alone at **+2.198 bp, t=+2.05** — indistinguishable from the indices. The auction
   fingerprint, the whole justification for the family, is *absent* in the very slice
   being proposed. This is a broad post-2023 intraday-reversion shift across futures
   generally, not anything about the equity closing auction.
3. **The net evidence is not significant.** On the only two instruments where it clears
   cost (MNQ, MES): net **+1.374 bp/trade, σ = 21.2 bp, n = 707 → t = 1.72.**

The implied annualised Sharpe *if the point estimate were true* is ≈1.6, which would clear
the roadmap's ~1.3 pass bar. That is precisely why it must not be acted on: an attractive
point estimate with t=1.72 from a post-hoc slice is the exact shape of every artifact in
Appendix A.

**Power:** confirming +1.37 bp net at 80% power (α=0.05) needs **~1,875 trades ≈ 3.7 years**
of forward MNQ+MES observation. The effect is too small relative to its noise to be
settled quickly. Any forward book must be sized as an option on that, not as a position.

## 4b. Independent reproduction (Law 8 — never quote a delegated result unreproduced)

A subagent was given the measurement **specification in words only**, explicitly barred from
reading any script in `research/`, and told to write its own implementation and report its
own numbers. Full-history gross reversal, its numbers vs mine:

| cell | independent repro | this analysis | agree |
|---|---|---|---|
| MNQ W15 | −0.282 | −0.28 | ✓ |
| MNQ W30 | +1.051 | +1.05 | ✓ |
| MES W15 | +1.401 | +1.40 | ✓ |
| MES W30 | +1.389 | +1.39 | ✓ |
| M2K W15 | +1.335 | +1.33 | ✓ |
| M2K W30 | +1.453 | +1.45 | ✓ |
| CL W15 | +0.424 | +0.42 | ✓ |
| CL W30 | −0.135 | −0.14 | ✓ |
| GC W15 | −0.186 | −0.19 | ✓ |
| GC W30 | −0.102 | −0.10 | ✓ |

10/10 agree, despite a genuine methodological difference: the reproduction used idealised
pivot-close-to-close returns while this analysis used actual next-bar fills. The
measurement is not implementation-dependent.

**The reproduction independently strengthened the kill.** In the 2025+ slice it found the
control instrument **CL at +2.198 bp, t=+2.05** — as strong as any index. Combined with the
pooled control result (+0.752, t=+2.28), the auction fingerprint is not merely weakened in
the recent period, it is **absent**. The recent effect is a broad intraday-reversion shift
across futures generally, not something about the equity closing auction. Its own summary,
unprompted: *"Given 10 independent-ish cells tested, two hits at t≈2.1–2.3 is roughly what
you'd expect by chance."*

## 4c. Relationship to c23 (the premise this program rested on)

The roadmap justified reopening this family with: *"c23 | Close momentum | Died on a
mis-calibrated state gate (zero-trade artifact) — mechanism never cleanly tested."* That
premise was checked rather than assumed. c23's results directory is gone (the 2026-07-26
purge), so it was verified from source: `research/cycle23_prop_close_momentum_state.py`.

c23 screened *close **momentum*** (continuation only) on MNQ/MES, gated on "broader
intraday trend state, late-session VWAP persistence, and morning-agreement filters", and
evaluated through the Topstep/TradersLaunch wrapper pair. So it tested one direction, on
two instruments, behind three conjunctive gates, inside a prop wrapper.

The premise holds, and this program is a strict superset of it: both directions, 16
instruments, no gates, a pre-registered treatment/control design, and 11 years. It
independently confirms c23's kill of continuation (H1) and additionally closes reversal
(H2). **The close family can now be marked cleanly tested rather than untested.**

## 5. Ledger entry (Appendix A format)

| Cycle | Family | Verdict | Blocker |
|---|---|---|---|
| close-2026-07 | Close/MOC continuation (H1) | reject | No effect. Mechanism absent; index complex mean gross −0.70 bp. |
| close-2026-07 | Close/MOC reversal (H2) | reject | **Cost wall + regime instability.** Gross ~0.7 bp full-history vs 0.7–2.3 bp RT cost; regime sign flips (F4 fail); gauntlet 5/9 fail; net Sharpe −0.64. |

**Reopening conditions** (per Law 7, blocker-change triggers):
- Execution at materially below the current 0.7 bp RT floor on a Nasdaq/S&P wrapper.
- The recent gross effect persisting **and** growing beyond ~2.5 bp, confirmed forward on
  data not used here (see §4 power note).
- The control group reverting to flat in the recent period, restoring the F2 fingerprint —
  which would convert this from "broad reversion drift" to a genuine auction effect.

**Explicitly NOT a reopening condition:** more windows, more instruments, or a gate on top.
The family was tested on 11 years across 16 instruments with fixed windows. Re-searching
parameters on the same data would be a repeat, not research.

## 6. What this cost and what it produced

One session. The durable output is `research/gauntlet.py` (§Tier 5.1), which is now the
harness for all future ideas and which caught two defects in its own first application:
a `mirror_test` that negated stored returns instead of recomputing from prices (so it could
never detect a price/return inconsistency), and a deflated-Sharpe that compared a z-score
against a Sharpe (reading 0.0 even for a planted, obviously real edge). Both are fixed and
covered by `research/test_gauntlet.py` (24 assertions, all passing, each verified against a
planted bug).
