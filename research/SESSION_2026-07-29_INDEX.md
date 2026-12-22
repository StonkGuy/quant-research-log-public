# Research Session 2026-07-29 — Index

Single entry point for everything produced this session. All work is **additive** (new files
only); no tracked file was modified, nothing was deployed, nothing was committed.

Method note: every question below was **pre-registered** — falsification criteria and kill
rules written to disk *before* the relevant statistic was computed — and every economic
number went through `research/gauntlet.py`.

---

## 1. New infrastructure (Roadmap Tier 5.1)

| file | what |
|---|---|
| `research/gauntlet.py` | The reusable overfit harness. 10 checks: overlap audit, structural next-bar fill, cost sensitivity, mirror/price-consistency, no-stop, regime split, leave-one-out, CSCV/PBO, deflated Sharpe, tradability. |
| `research/test_gauntlet.py` | Self-test. 24 assertions, each verified against a **deliberately planted bug**; PASSes a synthetic edge, FAILs pure noise. |

Trades can only be constructed via `build_trades()`, which fills at the next bar's open by
construction, and costs come from the module's own table — so a caller cannot smuggle in
look-ahead or book gross P&L as net.

**Four defects the harness caught in itself, through real use:**
1. `mirror_test` negated stored returns instead of recomputing from prices → could never
   detect a price/return inconsistency.
2. `deflated_sharpe` omitted its scale factor → compared a z-score against a Sharpe, reading
   0.0 even for a planted, obviously real edge.
3. `cscv_pbo` fired spuriously on fixed-weight books → now measures effective independent
   configs and returns n/a with a note.
4. `deflated_sharpe`'s answer hinged on an unstated `n_trials` → now returns the whole
   sensitivity curve.

## 2. Research questions closed

| # | question | verdict | doc |
|---|---|---|---|
| 1 | Close / MOC family (Tier 4.1) | **CLOSED** — 5/9 gauntlet fail; regime sign flips (+0.08/−1.42/+0.45/+1.98); net Sharpe −0.64 | `CLOSE_FINDINGS_2026-07-29.md` |
| 2 | Was there a post-2023 reversion regime shift? | **R1 rejected** — no rise in any group; crypto (pre-registered arbiter) *declined* | `REVERSION_REGIME_FINDINGS_2026-07-29.md` |
| 3 | Are the E8 book and HL canary the same bet? | **R3 rejected** — ρ = −0.021 (p=0.90). Diversification is **real** | same |
| 4 | Crypto x-sec MR under maker execution (c167/c168) | **PERMANENTLY CLOSED** — reopening condition MET, still fails; bar quantified | `CRYPTO_XSEC_RETEST_2026-07-29.md` |
| 5 | Has crypto funding re-richened? (basis-carry trigger) | **No — collapsed 88%** vs 2024 | `CRYPTO_FUNDING_REGIME_2026-07-29.md` |

Pre-registrations: `CLOSE_PREREG_2026-07-29.md`, `REVERSION_REGIME_PREREG_2026-07-29.md`.

## 3. Live-capital findings

> **Note added 2026-12-22:** the gap book in this table was later closed. See the note at the top
> of `LIVE_BOOK_AUDIT_2026-07-29.md`.

| finding | doc |
|---|---|
| Gap book **passes 8/9** gauntlet checks; all regimes positive; 2% stop independently confirmed **non**-load-bearing (no-stop 1.517 > with-stop 1.343) | `LIVE_BOOK_AUDIT_2026-07-29.md` |
| Its Sharpe 1.343 is an **UPPER BOUND** — deflated Sharpe falls to 0.65 at a realistic search size | same |
| **Vol sizing:** lifecycle EV rises monotonically to a peak at **0.70%** daily vol; 0.65-0.70% is a well-supported zone. Convex cushion sizing independently validated (14x bust reduction). | `E8_VOL_KNEE_2026-07-29.md` (not included in this public copy) |
| **⛔ RETRACTED within that note:** my P(bust) at vol >=0.75% was a single-observation artifact (one -3.48 sigma day crossing the fixed 2.5% DLL at exactly 0.719% vol). Do not quote "0%->15.7%" or "60.6%". | same, §3b |
| **⚠️ Still actionable:** zero of 1,164 historical days touch the DLL at <=0.70% vol; at 0.75-0.80% two do. Closing the realised-vs-design vol gap silently crosses that point — looks like a bug fix, changes the risk profile. | same, §3 |
| **Nothing contradicts the deployed 0.80%** — an earlier sweep (sweep-3) already modelled the funded-bust tradeoff and found eval EV *flat* 0.65-0.95%. Both analyses put 0.65-0.70% in the good zone. | same, §3b |
| Sim-fidelity trap found: **E8's DLL is a fixed 2.5% of INITIAL balance** — a sim that scales size with grown equity makes a *winning* account walk into the limit | same, §3b |
| Convex cushion sizing independently validated (cuts bust 14x at 0.52% vol) | same |
| P(pass) is **robust** to the Sharpe haircut (78.5% → 65.6% → 55.4%) — the replication case does not hinge on the optimistic number | same |
| Documentation trap: two different "consistency" rules in the repo, both correct, easily misread | same, §4b |

## 4. Ledger updates (for ALPHA_ROADMAP Appendix A)

| entry | change |
|---|---|
| Close momentum (c23) | was *"mechanism never cleanly tested"* → **now cleanly tested and closed**, both directions, 16 instruments, 11 years |
| Crypto x-sec residual MR (c167/c168) | was *"reopens with maker venue"* → **condition met, still fails.** New bar: all-in RT below **2.06 bp**, which is a market-making rebate tier |
| Basis carry | reopening trigger *"funding re-riches"* → **unmet and receding.** New threshold: HL funding sustained **>10%/yr** AND HL spot majors tradeable |

## 5. Known limitations (read before trusting any number above)

- **All E8 numbers use CME futures (mes/gc/cl) as a proxy for the CFDs actually traded.**
  Basis and CFD session differences are unmodelled. This affects §3 throughout.
- **The DLL model treats the daily close-to-close return as the full intraday excursion**
  (roughly right for an intraday-flat book, but real excursion is larger), and it does **not**
  model the deployed **DLL breaker**. Combined with the single-day artifact above, no P(bust)
  in this session should be treated as a calibrated number — only the *ordering* below 0.72%
  vol, where zero historical days touch the limit, is dependable.
- **No live system state was verified.** Per standing policy there was no VPS access; all
  live claims are inferred from the repo and memory.
- **The R2 reversion loading fails its placebo test** and is recorded as suggestive only.
- **CRF has one unswept parameter** (the 1.5σ shock threshold), set a priori.
- **The close study's post-2023 residual is not fully explained** — shown *not* to be a
  reversion regime shift, and the independent reproduction judged it consistent with noise
  across ~10 tested cells, but no positive explanation was established.

## 6. What I did NOT do

- No commits, no pushes, no deploys, no VPS access, no sizing changes.
- No strategy proposed from the reversion factor (forbidden by its own pre-registration K3).
- The `execution/current_alpha_candidates.py` registry was deliberately left untouched —
  editing it breaks liq strategy hashes and proof windows.
