# Pre-Registration — Cross-Asset Intraday Reversion Regime & Live-Book Exposure

**Written 2026-07-29, before computing any reversion-factor statistic.**
Follows `research/CLOSE_FINDINGS_2026-07-29.md`, which found (as an unexplained by-product)
that intraday reversion strengthened post-2023 in BOTH equity indices and non-auction
commodity controls (crude oil +2.20 bp, t=+2.05, as strong as the indices).

---

## 1. The question that matters

Both live books are reversion books:

| book | venue | reversion content |
|---|---|---|
| E8 gap book (LIVE, the one validated positive-EV asset) | CFD | SP gap-**FADE** + WTI gap-**FADE** (2 of 3 legs); XAU is continuation |
| HL canary (LIVE, size [redacted]) | Hyperliquid | **liq-reversion** leg (from c330, the sole survivor of Eras 4–5) |

They are currently treated as independent bets in different asset classes. If a single
cross-asset intraday-reversion regime factor drives both, then:

- their diversification is **illusory** — one hidden factor, two expressions;
- the gap book's Sharpe is **regime-contingent**, not structural;
- and a reversion-regime turn would hit both books **simultaneously**.

That is a portfolio-risk question about live capital, which outranks any new-alpha hunt.

Suggestive prior (not evidence — it is what motivated the test): the gap book's own spec
reports per-year Sharpes 2022 −0.47, 2024 +1.07, 2025 +1.96, which has the same monotone
shape as the close-reversion factor measured by era (+0.08 / −1.42 / +0.45 / +1.98).

## 2. The factor (fixed now, zero free parameters)

**IRF — Intraday Reversion Factor.** For each instrument, for each calendar month,
compute the AR(1) coefficient of non-overlapping 30-minute log returns within the
instrument's active session. Define

    IRF_instrument,month = -AR1

so that **positive = reversion**, negative = momentum. The cross-asset factor is the
equal-weighted mean of instrument IRFs within a group.

Groups, fixed in advance:
- **US index**: mnq, mes, m2k, ym
- **commodity**: cl, ng, gc
- **rates/FX**: zb, zn, 6e, 6j
- **crypto**: the 15 Binance 5m assets (btc, eth, sol, bnb, doge, ltc, link, avax, atom, aave, arb, op, inj, sui, and any remaining)

Crypto uses 24/7 UTC days; futures use the RTH session. 30 minutes = 30 bars (1m futures)
or 6 bars (5m crypto).

## 3. Hypotheses

**R1 — Common factor.** IRF has risen post-2023 in *all four* groups, including crypto.
Crypto is the decisive group: it has no cash close, no MOC auction, and no overnight gap,
so if reversion strengthened there too, the phenomenon is macro/structural (market-making
capacity, systematic vol supply), not an equity-microstructure story.

**R2 — Live-book exposure.** The E8 gap book's monthly returns load positively and
significantly on IRF (index+commodity groups). If beta is large, its edge is a regime
expression rather than a structural constant.

**R3 — Hidden correlation.** If R1 and R2 hold, gap-book and crypto-reversion returns are
positively correlated *through IRF*, i.e. the two live books are less diversified than
assumed.

**H0.** IRF is flat/noisy, group changes are inconsistent, and gap-book returns show no
loading. Then the close-research by-product was noise and both books stand on their own.

## 4. Falsification / kill rules, fixed now

- **K1 — bounce confound.** Bid-ask bounce produces *negative* AR(1) mechanically, and
  spreads have narrowed over the decade, which would push measured IRF **down** over time.
  So a *rising* IRF cannot be manufactured by bounce — but a rising IRF that is
  concentrated in the widest-spread instruments must still be reported as suspect. I will
  report IRF against instrument cost, as in the close study.
- **K2 — R2 requires significance, not sign.** A positive but insignificant beta
  (|t| < 2) is recorded as "no established exposure", not as support. n is ~40 months;
  this test is underpowered and I state that in advance.
- **K3 — no strategy is proposed from this.** This is a risk-characterisation study. If
  IRF turns out predictable, that is a *separate* pre-registration, not an extension of
  this one. I will not convert a risk factor into a timing signal inside this document.
- **K4 — crypto is the arbiter of R1.** If crypto IRF does NOT rise while equity does,
  R1 is rejected and the phenomenon is equity-specific; the "common factor" framing dies
  regardless of how good the equity picture looks.

## 5. What I will report either way

The IRF time series per group, the gap-book regression with its t-stat and R², and an
explicit statement of power. A null result is a publishable outcome here: it would mean
the two live books really are independent, which is itself worth knowing.
