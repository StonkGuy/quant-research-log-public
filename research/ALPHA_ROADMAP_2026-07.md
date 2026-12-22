# Alpha Roadmap — 2026-07-02

> **Note added 2026-12-22:** this is a snapshot of 2 July 2026, left as written. Both live books
> it describes have since stopped. The notes of 6 August 2026 record that the overnight gap
> signal had decayed to zero, and they list
> gap-fade among the closed families (`SESSION_DIRECTION_PREREG_2026-08-06.md`,
> `SESSION_DIRECTION_FINDINGS_2026-08-06.md`).
> The crypto account was paused by 8 August (`VENUE_EXPANSION_INTAKE_2026-08-08.md`).

Brainstorming + planning only. Nothing here is executed. Synthesized from the **full cycle
history (c1–c435 + vn_lanes + the e8_gapfade / e8_multistrat / canary arcs, ~478 numbered
efforts)** and the live state as of 2026-07-02. Appendix A is the complete dead-end ledger —
read it before proposing any new research direction. Raw records: `AGENTS.md` (not included in this public copy) `§Error Memory
Notes` (~150 curated lessons), `results/multi_market_research/*/verdict.json` (260 machine
verdicts), `APPEND_ONLY_DECISIONS.md`.

---

## 1. Where we actually are (ground truth)

| Book | State | Honest metric |
|---|---|---|
| **E8 gap book** (SP gap-fade + XAU gap-cont + WTI gap-fade, intraday-flat) | LIVE since 2026-06-29 on the E8 account | Causal OOS Sharpe ~1.3–1.7, CPCV PBO 10–26%, sim pass ~92%, first live day clean |
| **E8 multistrat overnight book** (FX 28-pair reversal + carry + commod trend + DOW-MR gated) | DISABLED — swap-killed | Gross Sharpe ~1.1 → **net 0.33** after real CFD swap |
| **HL canary** (4h trend-carry + liq-reversion, from c330's lone `alpha_positive`) | LIVE, size [redacted], actively routing, $0 lost to bugs | Holdout Sharpe ~1.29 but −55% full-history DD; directional HL alpha conclusively exhausted |
| **CME-futures cycle portfolio** (c338–c433, 16 "accounts") | Never deployed; EV figures **overlap-inflated artifacts** (c434) | Faithful sim: Sharpe ~0.2, cannot pass E8 |

**The one validated, deployed, positive-EV asset we own is the E8 gap book.** Everything
below is ranked by how it compounds that fact.

## 2. The laws (what ~478 cycles bought us — every new idea must clear these)

1. **Pass ≈ f(Sharpe × velocity).** E8 geometry (8% target, 2.5% DLL, 2% daily cap, no
   time limit) needs faithful Sharpe ≥ ~1.3 for reliable pass; a zero-edge strat passes 21%.
   Diversification only helps if the new leg's *standalone* Sharpe is near the base's (~1.0+).
2. **Swap is the binding cost for overnight CFD holds** (~0.5–1bp/night × leverage, triple
   Fridays). Intraday-flat pays zero → net = gross. This is a *structural* edge, not a signal.
3. **The cost wall kills turnover.** Cross-sectional/hourly rotation dies on 2-leg spread at
   any realistic cost (indices ~0.7–2.4bp RT, FX ~0.5bp, crypto 10–50bp). First shown c167,
   re-proven independently in 2026-06 (c434d) — we paid for this lesson twice.
4. **The overfit gauntlet is mandatory**: no-stop test, fade-vs-continue test, next-bar fill,
   real per-instrument cost + tradability check, both-regime positivity, CPCV/PBO,
   leave-one-out, trade-count plausibility (overlap check). It caught 7+ artifacts in one
   week. Assume any pretty number is a bug until it survives the gauntlet.
5. **Mechanism map (empirical, robust)**: equity indices trend intraday (ORB+) and fade
   overnight gaps; gold gap-*continues*; oil gap-*fades*; commodities don't mean-revert at 1h;
   FX doesn't trend intraday; bonds/ags/FX-futures daily trend ≈ 0 Sharpe post-2010.
6. **Risk overlays that work are mechanical, not fitted**: vol-targeting at the profit-cap
   knee, convex cushion sizing (dominates flat), wide non-load-bearing stops, breakers.
   Regime-adaptive *weighting* mostly overfits; regime *gates* with a mechanism (DOW vol gate)
   can be real.
7. **Re-test past rejections whose blocker got fixed** (WTI was rejected only because a 1%
   stop whipsawed it; at 2% it's a core leg). The ledger in Appendix A records *reasons*, not
   just verdicts, precisely for this.
8. **Overlays on a fixed incumbent almost never promote.** ~150 cycles (c164–c318) of gates,
   filters, and children grafted onto the one trend-carry base produced **zero** promotable
   candidates. A gate on old alpha is not new alpha.

## 3. The strategic insight for "more alpha"

We are no longer signal-constrained on this data universe — we are **wrapper- and
replication-constrained**. The gap book's Sharpe (~1.5) is already above the reliable-pass
bar; the marginal hour spent hunting a 4th leg was shown to be ~worthless (exhaustively
closed), while the marginal hour spent putting the *same* book on a second account/firm
roughly **doubles** EV. Alpha now compounds through: (a) forward proof, (b) replication,
(c) payout extraction, (d) porting the *already-found* edges to wrappers where their
blockers disappear.

## 4. Ideas, ranked

### Tier 1 — Compound the validated edge (highest EV/effort, lowest research risk)

**1.1 Forward-proof the gap book before anything else.**
~2–4 weeks of live/paper evidence: realized-vs-modeled daily P&L (forward monitor pattern
from e8_multistrat), realized whipsaw λ, realized slippage vs 1.2–1.5bp assumption, gap-size
distribution drift. This is the gate for every replication idea below. Define the tripwire
now: e.g. 20-day realized Sharpe < 0 or any single day breaching −2.25% ⇒ halt + re-validate.

**1.2 Multi-account replication on E8.**
Same book, N accounts, staggered starts (staggering decorrelates attempt outcomes and
smooths fee cashflow). Sim says ~92% pass, median ~38–56d, fee $340–398. Each account is
nearly pure +EV once the live edge is confirmed. **Open questions to resolve first (rules,
not research):** does E8 permit identical strategies across accounts / same-direction
simultaneous trades (copy-trading policy)? Consistency-rule interaction with a book whose
P&L concentrates on big-gap days? Max accounts per identity/household?

**1.3 Multi-firm replication.**
Prior work says the strategy family passes FTMO/The5ers-style rules too, and the repo
already has per-firm analysis harnesses (`topstepx_current_leader_analysis.py`,
`traderslaunch_current_leader_analysis.py`, cross-firm wrapper comparisons c73). Per-firm
checklist (cheap, mechanical): instrument availability (SP/XAU/WTI CFDs or micro futures
ES/GC/CL), real cost table, DLL/target geometry, news-trading rules, payout mechanics →
re-run the competent sim per rule-pack. **Warning from the ledger:** c291–c295 found
alpha-positive candidates that failed *every* TradersLaunch and non-TradersLaunch wrapper
gate — wrapper geometry is a first-class filter, model it before buying anything.

**1.4 Funded-phase payout optimization.**
Existing policy: first payout at +12–14%, then ~+5–6% cadence, don't run hotter when funded.
Formalize: model payout EV per config (request %, cadence, vol when funded) with the faithful
sim. c70–c72 and c245–c249 all showed monetization dying at the payout bridge even when the
signal was fine — the funded phase is where the *actual dollars* come from and it has its own
failure modes.

### Tier 2 — Port already-found edges to wrappers where their blockers vanish

**2.1 Futures props for the overnight book (the swap wall is CFD-specific).**
The 4-leg overnight multistrat book is gross Sharpe ~1.1 and died only on CFD swap. Real
futures carry no swap. If a futures prop allows overnight holds on MYM/MES/M2K/6E-class
instruments (TopStep is flat-by-close, so no; check TradersLaunch/Apex-class), the overnight
book potentially revives near its gross Sharpe. Research task: enumerate futures-prop rule
packs (overnight allowed? trailing vs static DD? consistency %?) and re-run the multistrat
sim swap-free with their geometry. Biggest "found alpha, wrong wrapper" candidate.

**2.2 NatGas gap-continuation leg.**
Proven clean diversifier (standalone 0.70, corr −0.005, lifts book OOS 1.71→1.85) — rejected
ONLY because E8 doesn't list NG. Any wrapper that lists NG gets a strictly better 4-leg book.
Bundle with 2.1.

**2.3 DAX/Nikkei/FTSE gap legs when history matures.**
Blocked on short Eurex/IFLL history (Eurex from 2025-03). By ~mid-2027 there's 2y+. Cheap
calendar tripwire, not a project. FTSE gap-fade already showed 0.56/0.52 val/hold but FTSE
isn't on E8 — same "wrong wrapper" bucket as NG.

**2.4 HL basis-carry tripwire.**
Undeployable now (dead HL spot majors + compressed funding). Don't research; *monitor*:
monthly check of (a) HL spot major volumes, (b) trailing universe funding. If funding regime
re-riches (2024-style +27%/yr universe mean), the validated always-on basket re-activates.
~15 min/month, zero research spend.

### Tier 3 — Strengthen the live edge (bounded, gauntlet-gated)

**3.1 Execution capture on gap entries.** Limit-at-mid + market-fallback was validated at
+0.05–0.06 Sharpe on the FX leg and deferred for operational risk. For the gap book the
entry is a single known minute/day/leg — much smaller surface. Worth a costed design note;
deploy only after 1.1's forward evidence.

**3.2 Event-day conditioning (honest version).** E8 confirmed no news restriction. Test gap
behavior on CPI/FOMC/NFP days vs normal days — *as a robustness check first* (is the edge
event-concentrated? is worst-day risk event-driven?), and only then as a sizing condition.
Note the ledger: c34 (event/post-news structures) and every macro-gate cycle (c176–c200,
c250, c297, c299) died — the *conditioning* base rate is terrible; the *risk-audit* use is
free.

**3.3 Realized-λ feedback into sizing.** Once forward data pins the whipsaw λ and realized
vol, re-run the vol-knee sweep on *measured* numbers (0.65% base vol was chosen on modeled λ).
Mechanical, low-overfit, directly moves pass speed.

**3.4 Rejection-ledger re-scan.** One pass over Appendix A tagging each dead end with its
*blocker class* (cost / stop-width / wrapper / data-length / density / regime): any whose
blocker we've since fixed gets a cheap re-test. The WTI lesson says this is the
highest-hit-rate hunt left.

### Tier 4 — New alpha hunts (only after Tiers 1–2 are moving; each needs a mechanism first)

**4.1 Close-auction / last-hour effects.** The gap family monetizes the *open*; the close is
the other structural liquidity event on the same 1m data we already own. Mechanism-first
candidates: last-hour momentum into the close (institutional MOC flow), overnight-drift
harvesting on futures wrappers (ties into 2.1). Caution: c23 (close-momentum) died on a
mis-calibrated state gate, not on the mechanism — it was never cleanly tested. Full gauntlet.

**4.2 Volume/flow features on owned 1m data.** Volume-confirmed vs unconfirmed gaps, opening
volume percentile as a gap-fade filter. Cheap (no new data), but treat as robustness/sizing
inputs, not new legs — leg-hunting on these instruments is closed.

**4.3 Long-vol / options overlay.** The one genuinely convex asset class we never touched
(no data). Convexity-via-futures was rejected (negative Sharpe drag), but *actual* options
skew/vol-carry is a different mechanism. vn_lane_19/20/21 (vol-carry repricing, variance
delivery) also died on the VN market — but for data/monetization reasons, not mechanism.
Requires new data ($) and a wrapper that trades options — park unless deployable.

**4.4 Dead-until-conditions-change list:** see Appendix A. Any pitch matching an entry there
needs the recorded blocker to have *changed* (new data, new venue, new cost, new wrapper) —
otherwise it is a repeat, not research.

### Tier 5 — Meta / infrastructure that raises research velocity

**5.1 Package the gauntlet.** The overfit-killing checklist currently lives in scattered tmp
scripts. A single reusable `research/gauntlet.py` (no-stop, fade-vs-continue, next-bar fill,
per-instrument cost + tradability, both-regime, CPCV/PBO, LOO, overlap/trade-count audit)
would cut per-idea cost ~5× and make delegated cycles trustworthy by construction.

**5.2 Rule-pack library + firm sim harness.** One YAML per prop firm + the competent sim →
"which wrapper fits this edge" becomes a 10-minute query. Directly serves 1.3/2.1.

**5.3 Live evidence dashboard.** Extend the VPS monitoring webapp with gap-book
realized-vs-modeled + canary ledger + per-account challenge state. The operator decision
loop (scale? halt? replicate?) runs on this.

**5.4 Data budget discipline.** Reserve for: futures-prop
rule-pack validation pulls (NG/6E deeper history), DAX-when-mature, and nothing exploratory —
daily bars at $0.03/instrument only when a Tier ≤3 idea demands them.

## 5. Suggested sequence (if/when we execute)

1. **Now → +3 weeks:** 1.1 forward-proof (passive) + 1.2/1.3 rules homework + 5.2 rule packs
   (cheap, parallel) + 2.1 futures-prop feasibility memo.
2. **On forward confirmation:** buy account #2 (E8, staggered), file firm #2 application;
   1.4 funded-phase model before the first account passes.
3. **On first pass/funding:** payout policy live; scale replication to the rules-allowed max;
   revisit 3.1/3.3 with real fill data.
4. **Background, always:** 2.4 + 2.3 tripwires; 3.4 rejection-ledger sweep once; Tier 4 only
   with idle capacity and a named mechanism.

**North star:** one validated Sharpe-1.5 intraday book × N wrappers × modeled payout
extraction beats any plausible new-signal discovery on the current data universe — the
cycles already proved both halves of that sentence.

---

# Appendix A — The complete dead-end ledger (all ~478 cycles)

Organized by era. Each row: what was tested → verdict → the *blocker*, because a dead end
only stays dead while its blocker holds (Law 7). Sources: `verdict.json` sweep (260
verdicts), `TOP_STRATEGIES_SO_FAR.md`, `AGENTS.md` (not included in this public copy) error memory, memory files.

## Era 1 — c1–c52 (2026-03): MNQ/futures intraday prop lanes

Bounded family-by-family search for a TradersLaunch/Topstep-passable intraday futures
strategy. **Every lane closed `kill` / `no_true_winner`.**

| Cycles | Family | Blocker |
|---|---|---|
| c11–c18 | Prop wrapper value maximizer, E8 signature CFD families, E8 forex retune | No survivor at gate; FX majors all killed at asset gate (c15) — never force a "least-bad loser" into deeper search |
| c21 | Europe-open drift | Dead economics |
| c22 | Opening-drive continuation | Dead economics |
| c23 | Close momentum | Died on a **mis-calibrated state gate** (zero-trade artifact) — mechanism never cleanly tested |
| c24, c26, c27 | Session boxes, initial-balance day-type, cross-instrument confirmation | Dead economics |
| c30, c31 | Failed-auction value acceptance, session-vol rotation | c31 was a true density failure (gate conjunction occurred 0 times) — audit gate-counts before believing zero-trade lanes |
| c34 | Event/post-news structures (BLS calendar) | Dead after cache/contract fixes |
| c35, c36 | TradersLaunch cycle13-lesson pivots | No true winner |
| c37 | Library search incl. OU pair spread (MNQ/MES) | Market-neutral futures pair died; also taught: floor equity at zero in pair backtests |
| c49, c51 | Crypto funding momentum, volatility breakout | Dead / audit-failing |

**Transferable:** intraday single-instrument futures "structure" families (drift, boxes,
auctions, day-types) are mined out on MNQ-class data. The era also produced most of the
process rules (single-owner locks, cache versioning, disk-first for paid data).

## Era 2 — c55–c104: crypto prop program + OANDA CFDs + policy search

TradersLaunch crypto rule packs, richer HL/Bybit data intake, OANDA multi-instrument CFD
screens, weekday policies, economic calendar joins, phase-adaptive policy search.
Verdicts: `RESEARCH_ONLY` across the board; **c94/95: "STOP TradersLaunch
commercialization"**; c89: "wrapper model too optimistic" — the recurring theme that the
wrapper sim, not the signal, was the fantasy.

## Era 3 — c106–c163: cross-prop translation + incumbent children

FULL_OOS controllers, cross-prop translation adapters (c108–c110), archive reruns, and
liq-density children of the trend-carry incumbent. c160's best prop-native child: `reject`.
**Transferable:** translating one strategy across prop wrappers does not manufacture EV the
base doesn't have.

## Era 4 — c164–c318: the mandate era. THE GRAVEYARD.

Cycle-164 mandate ("forced-flow absorption") opened a ~150-cycle tournament of new signals,
gates, and overlays. **Every single cycle from 165–318 ended reject / not_proven /
not_supported. The paid-prop queue was formally CLOSED at c315.** Families, so nobody
re-pitches them:

| Cycles | Idea | Verdict / blocker |
|---|---|---|
| c167, c168 | Crypto cross-sectional residual MR, hourly | **Cost wall** — "structurally destroyed by costs". Re-proven 2026-06 (c434d). Reopens only with maker-fee venue + proven queue priority |
| c171, c288 | NQ/ES + MNQ/MES intraday relative value / dislocation | Not proven — index pairs share one beta, spread has no edge after cost |
| c176, c190 | VIX / vol-regime gates (MNQ trend, crypto) | `alpha_weak`. c176 is the least-dead (on the calm-regime bench watchlist) but needs fresh walk-forward |
| c180 | Credit-stress gate (MNQ) | Weak |
| c185 | Fear & Greed sentiment | Not proven |
| c195, c216 | OI crowding (alt/major, top-10 flow) | Not proven |
| c200 | Macro composite regime | Not proven |
| c205–c215 | Cross-venue funding (Bybit 2nd venue, tri-venue, low-turnover geometries) | "Failure but informative" ×6 — venue history too short, edge not there |
| c220, c250 | MNQ intraday momentum (raw, COT-gated) | Weak; COT gating didn't help (also c297 COT risk throttle) |
| c225 | NQ/ES daily regime switch | Not proven |
| c227–c232 | Regime classification + promotion-gate audits | "Regime classification not enough yet"; audits found contamination, no promotions |
| c241 | Crypto intraday timing (OHLCV) | Not proven |
| c245–c249 | Prop payoff/cadence/wrapper-fit/subset/split-architecture audits | All "not proven" — monetization dies at the payout bridge |
| c252–c254 | (robustness variants) | `alpha_not_robust` |
| c259 | Crypto cross-asset dispersion | Not proven |
| c263 | Crypto 5m OI-flush reclaim | Not proven |
| c266 | Failed-auction overlay on incumbent | Not proven |
| c268–c281 | Prop bridge/horizon/loss-lock diagnostics, MIM/BBO confirmation, strict liquidation coverage | Blocked: MLOFI-LCM needs hourly liquidation + true LOB seams that don't exist (c274, c310) — substituting proxies "would create false edge risk" |
| c283, c290 | Cross-index midday pressure, MNQ BBO pressure | Not proven / weak |
| c285–c287 | Diagnostics | Contaminated / temporal robustness failed / no regime filter survived pre-recent slices |
| c291–c295 | TradersLaunch + non-TL wrapper attempts on positive-alpha candidates | **Alpha positive but wrapper geometry never cleared** — the era's most instructive verdict class |
| c294 | Paper-control frozen-weight cadence audit | `forward_proof_failed` |
| c298–c299 | Regime inversion, FRED-rates fresh-forward | Not promotable / not supported |
| c300–c317 | Fresh-forward audits, q94/q95 OI-divergence prop translation, data seams | Not supported; c317: no free source reproduces Binance premium-index fresh at bar close |

**Transferable meta-lesson (Law 8):** this entire era was overlays/gates on ONE incumbent
plus exotic data seams. Zero promotions in ~150 attempts. External-indicator gating (VIX,
COT, credit, sentiment, macro, rates) is a graveyard genre — 0 for ~10.

## Era 5 — c320–c337: microstructure data seams

| Cycles | Idea | Verdict |
|---|---|---|
| c320, c321, c332, c333 | HL L2 microstructure / BBO pressure | No edge, or "edge present but **not tradeable**" (c321, c325) |
| c327, c328 | OI-metrics crowding, book-depth imbalance | Not proven / too weak economically |
| c329, **c330** | Coinalyze liquidation signals | c329 stillborn (density); **c330 `alpha_positive` → became the live canary's liq-reversion — the sole survivor of Eras 4–5** |
| c334 | HL funding-rate fade | Invalidated by **trade overlap** (first appearance of the bug class that later poisoned Era 6) |
| c335, c336 | Bybit OI surge | No qualifying signal / no positive EV |
| c337 | MNQ BBO pressure | No edge |

**Transferable:** microstructure seams fail on tradability/density, not statistics — check
execution feasibility and signal density *before* the backtest.

## Era 6 — c338–c433: the E8 CFD OHLCV era (the inflation)

Dozens of `profitable_found` verdicts (zscore_mr / mom3d_fade / ORB × MNQ/MES/M2K/DOW/XAU ×
US/EU/Asian sessions × W/H grids), assembled into a "16-account, ~$7.7k/yr" portfolio.
**c434 exposed the whole edifice:** level-triggered entries booked ~15× overlapping copies
per signal; intraday DLL wasn't marked; faithful re-sim → Sharpe ~0.2, 0% pass. Individually
notable within-era dead ends that remain true under faithful modeling:

- Commodities (GC/GLD/CL) never mean-revert at 1h in any session (c346, c350c, c353, c362).
- MYM zscore: no edge; the "EV=$385" was a **Flash-model hallucination** (c350a/c351) — never
  accept delegated results without reproduction.
- ORB doesn't transfer off MNQ (c355, c357, c401, c402); HOLD=16 kills ORB.
- EURUSD/GBPUSD/USDJPY CFD scalps die on real spread (c343/344) — later softened by the real
  E8 cost table (FX ~0.5bp), which is what revived FX as a *daily reversal* leg, not a scalp.
- Stage-optimized risk only helps low-pass-rate configs (c341 yes; c347/c354 no/hurts).
- RSI-14, BB-20/60, peak-reversion, zero-cross exits: dead signal families (c427, c430b).
- DAX: unvalidatable, data starts 2025-03 (c432).

**Transferable:** the binding sim-fidelity checklist — no-overlap entries, intraday
mark-to-market DLL, per-trade cost, overnight swap, next-bar fills, causal ATR windows. Any
EV number from a sim missing one of these is fiction.

## Era 7 — c434–c435 + gapfade/multistrat arcs (2026-06): faithful era

Documented extensively in §2 and memory. Dead ends confirmed *with honest modeling*:
directional index MR (tail-clustering vs DLL), 1h index momentum (negative edge), daily
trend (deep DD), cross-sectional index MR (cost wall), 18-CFD cross-asset reversal+trend,
bond/FX-futures/ags daily trend (~0 Sharpe post-2010), commodity carry (premium gone
post-2010), FX intraday (any config), crypto intraday momentum+reversion at real cost
(incl. the CME-ETH lookahead artifact), convexity/skew re-weighting (Sharpe-negative),
velocity via higher-frequency intraday MR (faster = worse), gold-tilt (regime bet, not
hedge), Sharpe-tilt and inverse-corr leg weighting, conviction gating, multi-horizon FX
ensembles, silver/RTY 4th legs (correlated), coherence conditioning. Survivors: the gap
book, the (wrapper-blocked) overnight multistrat, FX carry @ half-weight, convex cushion,
vol-at-the-knee.

## Side quest — vn_lanes 01–42: Vietnam index futures (Entrade)

Auction mechanics, basis, expiry/roll, inventory flow, cash-futures transmission,
constituent/sector surfaces, dispersion, variance geometry, vol-carry repricing.
**All descriptive_only / alpha_weak / reject.** vn_lane_23 live-fire blocked on
credentials/adapter. One `alpha_supported` (lane 40 wrapper cleanup) immediately failed its
fresh-OOS forward audit. **Transferable:** the VN market's seams were measurable but not
monetizable at our size/costs; don't reopen without a broker/cost step-change.

## HL canary edge hunt (2026-06-29/30)

E8-gap port to crypto (−2.18), funding-carry directional (the "Sharpe 21" was a
stripped-risk decomposition artifact — never quote component-in-isolation Sharpe), premium
MR (persists, doesn't revert), OI-change fade (nothing): all dead. Delta-neutral basis
carry passes every gauntlet but is **undeployable** (dead HL spot majors) and
regime-compressed. Incumbent stays.

# Appendix B — Failure-mode taxonomy (why cycles die, ranked by body count)

1. **Wrapper geometry** (c291–c295, c245–c249, Era 6 post-c434, NG/FTSE legs): the signal is
   real but the prop rules/instrument list/payout bridge eat it. → Model the wrapper first.
2. **Cost/turnover wall** (c167, c343, crypto everything, cross-sectional everything):
   gross edge < round-trip cost × turnover. → Cost table before backtest.
3. **Sim-fidelity artifacts** (Era 6 overlap, entry-day booking, missing swap, same-bar
   fills, stop-manufactured Sharpe, stale-price cross-index closes): the edge exists only in
   the simulator. → Gauntlet.
4. **Density/tradability** (c31, c321, c325, c329, microstructure era): signal fires too
   rarely or can't be executed. → Gate-count + execution audit before economics.
5. **Regime luck** (BTC ORB, FX breakout, 2023-holdout crypto, gold tilt): one favorable
   window masquerading as edge. → Both-regime positivity or explicit regime-gate with
   mechanism.
6. **Overlay-on-incumbent futility** (all of Era 4): gates don't create alpha. → New leg must
   have standalone Sharpe.
7. **Data seams that don't exist** (c274, c310, c317, DAX, HL LOB history): the required
   input can't be sourced fresh/deep enough. → Verify the seam before designing the signal.
8. **Delegated-result hallucination** (c350a MYM; OpenHands "no changes needed"): → Always
   reproduce independently; use `orchestrate`=real-Pro, never Flash, for verification.

*Blocker-change triggers that legitimately reopen a dead end:* new wrapper lists the
instrument (NG, FTSE, Russell); a venue with maker rebates + depth (cross-sectional crypto);
funding regime re-riches (basis carry); data history matures (DAX ~2027, VN broker change);
a fixed mechanical flaw (stop width — recheck WTI-class rejections); HL spot majors revive.
