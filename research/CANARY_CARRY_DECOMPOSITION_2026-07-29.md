# Is the HL Canary's Edge Carry or Trend? — decomposition vs the funding collapse

**Date:** 2026-07-29
**Script:** `research/canary_carry_decomposition.py`
**Raw:** `results/canary_decomposition/`
**Sample:** 6 symbols (BTC/ETH/SOL/DOGE/LINK/AVAX), 12,695 4h bars, 2020-09 → **2026-03-08**
(the premium cache ends there).

⚠️ This is a **reconstruction** of the frozen trend-carry base on Binance data. It is not
the live HL book, and it does **not** include the liq-reversion gate. Absolute returns are
unleveraged research figures, not the canary's realised performance.

---

## The question

`CRYPTO_FUNDING_REGIME_2026-07-29.md` found crypto funding **88% compressed** vs 2024. The
canary runs a trend-***carry*** base, so I hypothesised its carry component was a mechanical
headwind explaining the weak forward evidence (t = +0.59).

**That hypothesis is REJECTED.** The answer is more useful than the hypothesis was.

## Finding 1 — carry income is NOT the edge. It is a rounding error.

Annualised, by year:

| year | gross (price) | **funding** | cost | net | net Sharpe | funding share of P&L |
|---|---|---|---|---|---|---|
| 2023 | +60.64% | **+0.40%** | 7.50% | +53.54% | 2.43 | **0.7%** |
| 2024 | +30.92% | **+0.90%** | 6.98% | +24.84% | 1.00 | **2.8%** |
| 2025 | +51.15% | **+0.87%** | 6.93% | +45.09% | 2.24 | **1.7%** |
| 2026 | +22.75% | **+0.27%** | 2.79% | +20.23% | 2.12 | **1.2%** |

Full sample: gross **+69.25%/yr**, funding **+2.61%/yr** — funding is **3.8%** of total P&L.

**The funding collapse therefore does not threaten the canary's P&L through carry income.**
"Trend-carry" is a misleading name for where the money comes from.

## Finding 2 — the edge is the CROWDING SIGNAL, which is built from funding + premium

The strategy's score is `trend − 1.0 × crowd`, where
`crowd = 0.5·z(funding) + 0.5·z(premium)`. Removing the crowd term entirely:

| year | net, trend-only | net, with crowd | crowd contribution |
|---|---|---|---|
| 2023 | +6.88% | +53.54% | **+46.65** |
| 2024 | **−0.42%** | +24.84% | **+25.26** |
| 2025 | +12.51% | +45.09% | **+32.58** |
| 2026 | **−0.43%** | +20.23% | **+20.66** |

**In 2024 and 2026 the trend leg alone is NEGATIVE.** The entire edge comes from the
crowding penalty. So funding matters to this book as **information**, not as **income** —
the opposite of the carry framing.

## Finding 3 — the crowd signal still works under compressed funding

The natural worry from Finding 2: if funding is 88% compressed, does its z-score degrade
into noise? Evidence says no. In 2026 — the most compressed year in the sample — the crowd
penalty still adds **+20.66pp**, turning a −0.43% trend-only book into +20.23%.

Z-scoring is scale-free, so compression of the *level* does not destroy the *cross-sectional
ranking* that the signal actually uses. Direct measurements agree the income channel is what
shrank, not the information channel:

- corr(monthly funding P&L, monthly funding level) = **−0.167, p = 0.16** (not significant)
- mean |monthly funding P&L|: 2024 0.078% → 2025 0.074% → 2026 **0.020%**

## Finding 4 (the actionable one) — the premium/funding FEED is the single point of failure

Combining Findings 1–3: the canary's alpha lives almost entirely in a signal computed from
the funding and premium series. That reframes a past incident.

An internal note records that the shared BFRTC base flatlined
in June 2026 because `_safe_load_premium` read a frozen `close` instead of a fresh
`premium_close`. This decomposition explains **why that was so costly**: a stale premium feed
does not degrade the book slightly — it removes the component responsible for **all** of the
edge in a trend-negative year, leaving a strategy whose standalone trend leg is ~0.

**Recommendation:** the signal-health guard (per an internal note) should
treat premium/funding staleness as a **first-class kill condition**, not a warning — it is
functionally equivalent to turning the strategy off while leaving it holding positions. If
that guard already covers it, this is corroboration that it is correctly prioritised.

## What this does NOT answer

- **The "all profit = May" hypothesis is untestable locally.** The premium cache ends
  **2026-03-08**, so the reconstruction is flat from April 2026 onward and cannot cover May.
  That observation concerns the live HL book, whose ground truth is on the VPS (the local
  mirror has diverged). It needs an operator pull, not a local reconstruction.
- **The liq-reversion gate is not modelled here**, so this says nothing about whether the
  gate adds or subtracts.
- The reconstruction is Binance-based; the live book trades Hyperliquid.

## Net effect on the earlier funding memo

`CRYPTO_FUNDING_REGIME_2026-07-29.md` §"Consequence 2" flagged a possible carry headwind on
the canary. **That flag is now withdrawn** — funding income is ~4% of the book's P&L, so an
88% compression of it costs on the order of 1% of P&L per year, not a material headwind. The
funding collapse remains decisive for *basis carry* (§"Consequence 1"), which is a pure
funding-harvesting strategy; it is close to irrelevant for the canary.
