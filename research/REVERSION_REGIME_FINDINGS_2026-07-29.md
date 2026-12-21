# Cross-Asset Reversion Regime & Live-Book Exposure — Findings

**Date:** 2026-07-29
**Pre-registration:** `research/REVERSION_REGIME_PREREG_2026-07-29.md` (written before any
reversion statistic was computed)
**Scripts:** `reversion_regime_factor.py`, `reversion_conditional_factor.py`,
`reversion_r2_robustness.py`
**Raw output:** `results/reversion_regime/`
**Universe:** 11 CME futures (2015–2026) + **15 Binance crypto assets** (2023–2026)

---

## Headline

1. **R1 REJECTED — there was no post-2023 reversion regime shift.** Neither unconditional
   nor conditional reversion rose, in any group, including crypto. The close study's
   post-2023 by-product is *not* a measurable regime change.
2. **R3 REJECTED — and this is the good news.** The E8 gap book and crypto reversion share
   **no** common factor (ρ = −0.021, p = 0.90). The two live books are genuinely
   diversified. The portfolio-risk worry that motivated this study does not hold.
3. **R2 — suggestive but NOT established.** The gap book loads *negatively* on conditional
   reversion (opposite to my hypothesis), robustly on 3 of 4 tests, but **fails the
   placebo specificity test**. Recorded as a monitorable condition, not a finding.

Per pre-registered **K3, no strategy is proposed from any of this.** It is risk
characterisation. Converting the R2 loading into a timing signal would require its own
pre-registration, and on this evidence it would not deserve one.

---

## 1. R1 — no regime shift (rejected in both forms)

**Unconditional** (IRF = −AR1 of non-overlapping 30-min returns), post-2023 vs pre:

| group | pre-2023 | post-2023 | delta | t | p |
|---|---|---|---|---|---|
| us_index | +0.0055 | −0.0095 | **−0.0150** | −1.12 | 0.267 |
| commodity | +0.0019 | +0.0074 | +0.0055 | 0.27 | 0.794 |
| rates_fx | +0.0272 | +0.0345 | +0.0072 | 0.39 | 0.697 |
| crypto (1st vs 2nd half) | +0.0189 | +0.0120 | **−0.0069** | −0.51 | 0.610 |

**Conditional** (CRF = reversion of >1.5σ shock moves — what the books actually trade):

| group | pre-2023 | post-2023 | delta | t | p |
|---|---|---|---|---|---|
| us_index | +0.0100 | −0.0176 | −0.0276 | −0.79 | 0.434 |
| commodity | +0.0196 | +0.0045 | −0.0151 | −0.29 | 0.773 |
| rates_fx | +0.0321 | +0.0604 | +0.0283 | +0.66 | 0.515 |

Nothing is significant, and US index reversion *fell* on both measures. **Crypto was the
pre-registered arbiter (K4) and it declined.** R1 dies on its own terms.

This also retires the loose end from `CLOSE_FINDINGS_2026-07-29.md`: the post-2023 close
effect is **not** explained by a broad reversion regime. It remains unexplained, and is
most likely what the independent reproduction called it — noise across ~10 tested cells.

## 2. R3 — the two live books are NOT the same bet

This was the question worth asking, because both books are reversion books (E8: SP + WTI
gap-**fade**; HL canary: **liq-reversion**), and they are currently sized as independent.

| pair | ρ | p | n |
|---|---|---|---|
| gap-book monthly return vs crypto conditional reversion | **−0.021** | 0.895 | 41 |
| index CRF vs crypto CRF | **−0.023** | 0.886 | 41 |

Crypto reversion and index reversion are **orthogonal**. The diversification between the
E8 book and the HL canary is real, not illusory. No sizing change is indicated.

## 3. R2 — the gap book's loading: suggestive, not established

Monthly regression, book return on CRF(index+commodity), n=42:

```
Baseline OLS       beta=-9.052  t=-2.46  p=0.0183  R2=0.131
P2 Newey-West(3)   beta=-9.052  t=-3.54            SURVIVES
P1 per-leg         SP -0.038 (t=-0.90) | WTI -0.088 (t=-1.25) | XAU -0.079 (t=-2.49)
                   ALL THREE NEGATIVE — including the gap-CONTINUATION leg
P3 leave-one-out   t in [-2.75, -2.02], all |t|>2  ROBUST
P4 PLACEBO         rates_fx CRF: beta=+5.159 t=+2.06 p=0.047   *** CONTAMINATED ***
                   crypto  CRF: beta=-0.635 t=-0.13 p=0.895    clean
```

**The sign is opposite to my hypothesis, and the reason is mechanically sensible.** The
book fades the gap at minute 61 and holds to the close. Its edge needs the *post-entry*
move to persist. A choppy, mean-reverting tape whipsaws the held position. So the book is
long "the gap reverts" but **short "intraday shocks revert"**. P1 is the discriminating
evidence: XAU is a gap-*continuation* leg, yet loads negative like the two fade legs — which
is what "post-entry persistence" predicts and what "gap-fading per se" does not.

**Why it is nonetheless not established:** the placebo fails. The book loads significantly
(p=0.047) on the rates/FX CRF — instruments it never trades. That is the test designed to
prove specificity, and it did not pass. With n=38 and p right at 0.047 this may itself be
noise (one marginal hit across two placebos is unremarkable), but the pre-committed
threshold is the pre-committed threshold. Note also that the pooled result is carried
mostly by **gold**: neither fade leg is individually significant.

**Effect size, for calibration:**

| quantity | value |
|---|---|
| a +1σ CRF month shifts the book | **−0.36σ** of its monthly return |
| variance explained | R² = 0.131 → **87% unexplained** |
| book mean, bottom-decile CRF (persistent tape) | **+2.124** |
| book mean, top-decile CRF (choppy tape) | **−0.558** |
| book mean, overall | +1.514 |
| months with negative book return | 13/42 (31%) |

So even taking it at face value, this factor is a *secondary* driver. It does not make the
gap book a regime bet.

## 4. What this means for live capital

- **No sizing change is indicated.** The diversification assumption between the two live
  books survives (§2), and the gap book's regime exposure is secondary at best (§3).
- **A monitorable condition, not a signal.** If the R2 loading is real, the gap book's bad
  months are *choppy-tape* months. CRF is computable monthly from data already on disk, so
  it can sit on the monitoring dashboard as a **diagnostic** — "is this drawdown the
  expected response to a choppy tape, or something new?" That is an attribution aid for the
  operator decision loop, not an input to position size, and per K3 it must not become one
  without separate pre-registration.
- **The gap book's realised record is unchanged and strong:** 2023 Sharpe +1.68, 2024
  +1.01, 2025 +1.75, 2026 +2.80. Nothing here casts doubt on the book.

## 5. Honest limitations

- **n = 42 months.** Every regression here is underpowered; this was stated in advance
  (K2), and it is why R2 is recorded as suggestive rather than accepted.
- **The gap book is reconstructed from CME futures** (mes/gc/cl) as a proxy for the CFDs it
  actually trades (SP.C/XAUUSD.C/WTI.C). Basis and CFD session differences are unmodelled.
- **CRF has one fixed parameter** (the 1.5σ shock threshold). It was set a priori and not
  swept, but it was not varied for robustness either — a sweep would be the natural next
  check if anyone revisits R2.
- **Crypto history is only 2023–2026**, so the crypto arm of R1 is a within-sample
  first-half/second-half comparison, not a true pre/post test.
