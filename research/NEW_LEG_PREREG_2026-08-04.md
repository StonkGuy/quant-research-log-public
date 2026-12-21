# Pre-registration — E8 gap book new legs: NIKKEI, NSDQ (2026-08-04)

Written **before** any statistic is computed. Kill rules below are binding.

## Why this reopens a closed question

`ALPHA_ROADMAP_2026-07.md` records the 4th-leg search as "exhaustively closed", and Tier 2.3
files DAX/Nikkei/FTSE gap legs as *blocked on short history*. Both statements rest on an
assumption about E8's instrument list that was never verified — no instrument dump existed
anywhere in the repo, and `execution/e8_multistrat_signals.py` carries a hand-maintained
34-symbol list.

`results/e8_instruments.json` (pulled 2026-08-04 via `TradeLockerAdapter.list_instruments()`,
read-only) is the ground truth: **46 instruments**. It changes three ledger entries:

- **NG is genuinely absent.** Tier 2.2 was correct. That dead end is now closed *with a source*.
- **FTSE is genuinely absent.** Tier 2.3 was correct on FTSE.
- **NIKKEI.C (Japan 225) and NSDQ.C (Nasdaq 100) are listed**, and we own deep 1m proxies for
  both (`nkd` 2022-01→2026-06; `mnq` 2019-05→2026-06). DAX.C is listed but `fdax` starts
  2025-03, so DAX stays blocked on data, as the ledger says. ASX.C is listed, no data owned.

The blocker on the Nikkei leg was "wrapper doesn't list it" *plus* an incorrect belief that its
history was short. Per Law 7 (a dead end only stays dead while its blocker holds), the blocker
is void. This is a legitimate reopening, not a re-sweep.

## Mechanism, declared a priori (NOT fitted)

Roadmap mechanism map: *"equity indices trend intraday (ORB+) and fade overnight gaps."*
Both new legs are equity indices. Therefore **both are declared gap-FADE in advance.**
The fade/continue choice is not a free parameter here and will not be flipped after seeing
results. If a leg's edge appears only in the *continue* direction, that is recorded as a
**failure of the a-priori mechanism**, not as a discovered edge.

## Design — held identical to the deployed book

0.5 x opening-ATR threshold, 60-minute ATR window, 2% intraday stop, next-bar causal fill,
session-close exit, `gauntlet.COST_BP_RT` cost table, equal weight. Reconstruction is the
same code path as `research/exit_timing_sweep.py`, which reproduces the live book's audited
Sharpe 1.343 exactly. **No parameter of the incumbent book is re-tuned.**

## Cells (grid is final; `n_trials = 3` for deflated Sharpe)

| # | leg | proxy | session window | rationale |
|---|---|---|---|---|
| 1 | NIKKEI | `nkd` | 09:30–16:00 ET | zero-freedom extension: identical window to every deployed leg (gc/cl also trade ~24h and use the US RTH window) |
| 2 | NIKKEI | `nkd` | 09:00–15:00 JST | the economically natural cell — gap is the Tokyo cash open; trade hours do **not** overlap the existing book |
| 3 | NSDQ | `mnq` | 09:30–16:00 ET | **correlated control.** Expected to show standalone edge and add nothing to the book. |

Cell 3 is a control, not a candidate. Its purpose is to prove the incremental test has teeth:
a procedure that promotes NSDQ is a procedure that promotes duplicates of SP.

## Kill rules (a leg must pass ALL of L1–L6 to be called promotable)

- **L1 Standalone.** Net Sharpe > 0.50 on its own full history, at the real cost table.
- **L2 Regime.** Positive net Sharpe in every regime block (2022 / 2023 / 2024 / 2025-26)
  present in that leg's history.
- **L3 Leave-one-year-out.** Sharpe with any single year removed >= 0.8 x full-sample.
- **L4 Cost.** Break-even cost multiple >= 3x.
- **L5 Diversification.** Daily-P&L correlation with the existing 3-leg book, |rho| <= 0.30.
- **L6 Incremental.** Adding the leg (equal weight, book re-normalised) must raise the
  4-leg book's **purged-fold OOS median Sharpe** by >= +0.10 over the 3-leg book measured
  on the identical overlapping date window. Full-sample Sharpe improvement alone does NOT
  satisfy L6.

- **L7** If cell 1 and cell 2 disagree, the **primary is cell 1** (zero added design freedom).
  Cell 2 may only be promoted over cell 1 if it passes L1–L6 *and* cell 1 also passes L1–L5.
  A cell-2-only pass is reported as suggestive and is **not** promotable — a session window
  chosen after the fact is exactly the freedom this rule exists to price.
- **L8** No grid extension, no re-tuning, no direction flip after seeing results.
- **L9** If nothing passes, the recorded result is **"3-leg book stands"**. Expected and acceptable.

## What will NOT be done

No commits to `execution/`, no deploy, no sizing change, no touch of
`execution/current_alpha_candidates.py` (editing it breaks liq strategy hashes / proof
windows). A pass here is a **proposal** requiring dry-run + paper validation before arming,
per the standing "never arm live blindly" rule.

## Known limitation, stated in advance

All numbers use CME futures as proxies for the CFDs actually traded (`nkd` for NIKKEI.C,
`mnq` for NSDQ.C). Basis and CFD session differences are unmodelled. This is the same
limitation the deployed book carries, and it is the reason a pass here is a proposal rather
than a deployment.
