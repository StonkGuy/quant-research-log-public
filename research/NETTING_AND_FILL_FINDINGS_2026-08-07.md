# Live fill telemetry, leg netting at live width, and a 2026 discrepancy

Three connected results from 2026-08-07. Two nulls and one thing that needs resolving.

## 1. Live execution cost, measured (`research/live_fill_markout.py`)

393 real fills, 2026-07-26 → 2026-08-07, six live coins, [redacted] notional.

- **39.2% maker**, realized fee **3.35 bps** of notional. That decomposes exactly as HL's
  schedule predicts (0.392×1.5 + 0.608×4.5 = 3.32), so the fee model is confirmed.
- Markout, signed by our side, against Binance 1m closes (HL retains only ~5,000 1m
  candles ≈ 3.5 days, too short; the HL/Binance basis is a near-constant offset that
  cancels in the maker−taker differential):

| horizon | maker | taker | maker − taker | t |
|---|---|---|---|---|
| +1m | −1.91 | −1.30 | −0.62 | −0.79 |
| +5m | −3.33 | −1.13 | −2.20 | −1.12 |
| +30m | −7.33 | −1.22 | −6.10 | −1.45 |

**No adverse-selection differential is significant.** Maker fills are worse-signed at every
short horizon, as theory says they should be, but at n=144/235 none is distinguishable from
zero. Total realized cost per side: maker ≈ 4.8bp (3.33 markout + 1.5 fee), taker ≈ 5.6bp,
blended ≈ **5.3bp**.

That validates the `COST_BP = 5.4` used across the canary cost studies. It does not beat it.

**Trap recorded:** the first run used HL's own candles and reported maker-first *costing*
5.67bp at +5m with t = −3.71. That was an artifact of HL's ~3.5-day candle retention
silently truncating the sample to 55 of 154 maker fills. Full coverage halved the effect and
removed its significance. Any markout study on HL must supply its own price history.

## 2. Leg netting at live width — rejected

`canary_multileg_netted` reports Sharpe 1.255 for 27 netted parameter legs, but at 50-name
width, which `canary_netted_realistic` already kills (−1.10 under real HL spreads, venue
stops, lot rounding and the $10 floor). Those two studies conflate **width** (refuted by
execution) with **leg netting** (a variance-reduction argument that costs nothing extra).

`research/canary_netted_live_width.py` separates them: same six names, same position count,
same cost regime as deployed — the one place the measured 5.3bp genuinely applies.

| construction | Sharpe | t | maxDD % | ann turnover |
|---|---|---|---|---|
| live 6-name, single config | 0.899 | 2.31 | −67.5 | 126.4 |
| 27 legs netted, same 6 names | 1.177 | 3.02 | −50.0 | 116.6 |

Full-sample that is +0.278 Sharpe at *lower* turnover and much lower drawdown, and the gain
survives 2.7 → 20 bp/side. It still fails, on era stability:

| era | live | netted | gain |
|---|---|---|---|
| 2020-2022 | 1.672 | 2.119 | +0.447 |
| 2023 | 0.232 | −0.327 | **−0.559** |
| 2024 | −1.219 | −1.190 | +0.028 |
| 2025 | 0.453 | 0.261 | **−0.192** |
| 2026 | 1.569 | 2.361 | +0.792 |
| **2023-2026** | **−0.025** | **−0.063** | **−0.039** |

The full-sample gain is entirely 2020-2022 and 2026. Over the four most recent years netting
is worth nothing and is negative in two of them. A construction improvement whose sign flips
by era is not a construction improvement. Same standard that vetoed direct crowding.

## 3. The open discrepancy — 2026 is strongly positive here

Both constructions score well in 2026: live **1.569** (+21.9% total, 1,303 bars), netted
**2.361** (+22.8%). That is hard to square with `canary-fade-2026-verdict`, which recorded a
2026-era **gross** Sharpe of −0.54 and last-90d t = 0.13.

Corroborating rather than contradicting it: the direct-crowding holdout independently showed
the deployed proxy book returning **+7.9% over 2026-07-10 → 2026-08-05**, and the live
account is **up over the last 7 days** (figures redacted).

The two readings differ in universe and construction (this uses the `load_panels` liquid-6
Binance panel), so they are not the same book. **This is the next thing to resolve**, and it
matters for sizing: the fade verdict is the stated reason the book is not run harder. If the
2026 edge is real, that constraint is wrong. If it is not, these numbers are.

Do not change live sizing on this file. It is a discrepancy, not a result.
