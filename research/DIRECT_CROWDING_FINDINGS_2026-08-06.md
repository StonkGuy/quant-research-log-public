# Findings — direct crowding from the HL fill tape vs the funding/premium proxy

Decision rules fixed in `DIRECT_CROWDING_PREREG_2026-08-06.md` before any return was
computed. Run: `python -m research.canary_direct_crowding`.

**Verdict: no measure survives. Nothing to deploy.**

## Window

2026-02-16 → 2026-06-04, 649 4h bars, 6 live canary coins. Short of the pre-registered
180 days because the pull was still running; the remaining tail is untouched holdout.

## Falsification checks

| check | result |
|---|---|
| zero-sum assert | pass — both sides of every fill cancel, parse is right |
| lag assert | pass — `corr(taker_flow, ret)` +0.359 same-bar, +0.052 lagged |
| coverage | pass — bars under 50 fills masked, not zero-filled |
| **mirror test** | **FAIL** |

The lag assert is the informative pass: taker flow is strongly correlated with the return
of the bar it is measured from, and that is aggression moving the print, not prediction.
Lagged it is +0.052. Every traded path below uses `.shift(1)`.

## Traded paths

| variant | Sharpe | t | total % |
|---|---|---|---|
| proxy (deployed) | −1.173 | −0.64 | −4.5 |
| trend_only | −1.407 | −0.77 | −4.2 |
| position | −0.371 | −0.20 | −1.7 |
| flow | −2.643 | −1.44 | −9.5 |
| position+proxy | −0.069 | −0.04 | −0.5 |

`position` and `position+proxy` clear all three pre-registered gates numerically
(+0.802 / +1.103 over proxy, same-signed in both halves, both beat `trend_only`).

## Why the gates do not carry

**The mirror test vetoes them.** `position` scores −0.371; sign-flipped it scores −0.144,
i.e. *better*. A real crowding measure must flip antisymmetrically. Improving in both
directions means the term is not predicting — it is de-risking. Subtracting a noisy
z-score from the score shrinks weights, which helps a book that was losing anyway. The
prereg states the falsification checks must pass "before any number is believed", so this
takes precedence over the gates.

Three supporting reasons not to argue with that:

1. Every variant is negative in absolute terms. "Beats proxy" means loses less.
2. t = −0.20 on the best variant. Indistinguishable from zero.
3. `flow` flipped scores +1.285, but taking it would be exactly the post-hoc sign flip the
   prereg forbids, and t ≈ 0.70 regardless.

## Weakness in my own design, recorded

The three gates were **Sharpe-threshold only, with no significance requirement**. Two
variants passed all three at |t| ≈ 0.1–0.2. Gates specified that way can be cleared by
noise. Any future pre-registration needs a t-gate alongside the effect-size gate.

## What this closes

The `canary-edge-is-binance-input-specific` puzzle had two branches: HL's price-based
proxy is a poor crowding measure, or the Binance 1.52 Sharpe is an artifact. Crowding
measured *directly* off HL's own tape does not beat HL's proxy, so the first branch is
closed and the suspicion moves to the Binance side.

Not tested here, and still open: whether Binance's *tape* would beat Binance's proxy.
That would need an equivalent whole-exchange fill feed, which Binance does not publish.

---

# Round 2 — holdout extension. Verdict: dead.

Decision rules fixed in `DIRECT_CROWDING_HOLDOUT_PREREG_2026-08-06.md` before the market-input
cache was refreshed. Round 1 above is superseded on its *reasoning* but not its conclusion:
`position+proxy` does not deploy.

## What changed since round 1

Round 1 ran on 859 bars because the market-input cache stopped at 2026-07-09 while the tape
already reached 2026-08-05. Refreshing the inputs added 162 bars that no variant had seen.

The mirror test — the check that killed round 1 — was also only ever applied to the two single
measures. `position+proxy`, the one variant clearing all three gates, had never faced it. It
now does, in two forms, and **passes both**: flipping the whole crowd term gives +1.685 →
−3.229, and flipping only the tape half while holding the proxy fixed gives +1.685 → +0.243.
So `crowd_position` genuinely carries signal on the fitted window. Round 1's stated reason for
rejection (`position` fails the mirror) also reversed on the longer window. Neither rescues it.

## The two windows

| variant | W (1,021 bars) Sharpe | t | **H (162 unseen)** Sharpe | H total % |
|---|---|---|---|---|
| proxy (deployed) | +0.767 | 0.52 | **+8.286** | **+7.9** |
| trend_only | −0.560 | −0.38 | +0.483 | +0.4 |
| position | −0.560 | −0.38 | −1.288 | −1.2 |
| flow | −1.391 | −0.95 | +0.703 | +0.4 |
| position+proxy | +1.685 | 1.15 | +4.002 | +3.2 |

## Gates

| gate | result |
|---|---|
| G1 holdout sign (≥ 0 over proxy) | **FAIL** |
| G2 W: t ≥ 1.5 and gain ≥ 0.30 | **FAIL** (t = 1.15) |
| G3 both mirrors degrade ≥ 0.5 | pass |
| G4 blend sweep monotone-then-turning | pass |
| G5 beats trend_only on W and H | pass |

G1 fails, and the prereg maps that to dead with no re-cut. G2 fails independently.

## Why the headline number rose while the variant died

`position+proxy` went from +1.322 on 859 bars to +1.685 on 1,021 — which reads like
confirmation and is not. Over the same added bars the **proxy** went from −0.633 to +0.767.
July was a strong month for the whole book, and a full-window average blends the bars that
chose the variant with the bars meant to test it. Isolated, the unseen bars say the opposite
of the blend: the deployed proxy earned +7.9% and adding the tape measure cut that to +3.2%.

The prereg's power note called this in advance — H has ~160 bars and cannot *confirm* a sign,
only kill one. It killed one.

## What this closes, for real this time

The `canary-edge-is-binance-input-specific` branch "HL's price proxy is the weak link" is
closed on stronger evidence than round 1 had. Crowding measured directly off HL's own tape
does not beat HL's price proxy out of sample, and on unseen bars actively degrades it. The
remaining suspicion sits on the Binance 1.52 Sharpe being an artifact.

Not tested, still open: whether Binance's tape would beat Binance's proxy. Binance publishes
no whole-exchange fill feed, so that needs an aggTrades-derived proxy.

## Incidental, not a result

The deployed proxy book returned +7.9% over 2026-07-10 → 2026-08-05 (t = 2.25, 27 days). One
month is not evidence of the fade reversing; recorded so a later look does not mistake it for
a new finding.
