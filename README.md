# Quant research log

A public record of systematic trading research: pre-registrations, findings, and the
decisions that followed from them. Most of what is here is **negative results** — hypotheses
that were specified in advance, tested, and rejected.

That is the point. A research log that only contains winners is a log with survivorship
bias baked into it. This one keeps the losers, with the numbers that killed them.

## Start here

Four studies that show how the process works:

1. [A new index leg, killed on held-out data](research/NEW_LEG_FINDINGS_2026-08-04.md) (section 4).
   A Dow leg passed every other check and failed only the deflated Sharpe ratio, because it had
   been picked from six candidates. On seven earlier, unused years it lost money, so it was closed.
2. [Crowding measured from the trade tape](research/DIRECT_CROWDING_FINDINGS_2026-08-06.md).
   The combined signal looked better on the full window and did worse than the existing one on
   the unseen part.
3. [Crypto mean reversion under maker fees](research/CRYPTO_XSEC_RETEST_2026-07-29.md). The gross
   edge is real, but it needs costs below 2.06 bp a round trip and the best available was 2.8 bp.
4. [An audit of my own live book](research/LIVE_BOOK_AUDIT_2026-07-29.md). It passed 8 of 9
   checks and failed the deflated Sharpe ratio. The book was later closed when its signal faded.

## How the process works

The studies from late July 2026 onward mostly follow three steps:

1. **Pre-registration** (`*_PREREG_*.md`) — the hypothesis, the exact data window, the cost
   model, and the decision rule are all frozen *before* any return is computed. The rule
   names its own kill conditions. This is what stops a p-hacked result from being written up
   as a discovery after the fact.
2. **Findings** (`*_FINDINGS_*.md`) — what the frozen rule returned, including when it
   returned "no". Where a finding overturned an earlier one, the correction is written into
   the file rather than replacing it silently.
3. **Decision** (`docs/adr/`, `docs/decisions/`) — the resulting call, and what was ruled out
   by it.

Audits, status notes and some re-tests have no pre-registration of their own. The studies were
uploaded here in a single commit, so this repository's git history cannot show that a
pre-registration was written before its result. The dates are the ones written in the files.

## The overfitting harness

`research/gauntlet.py` is the shared test battery. Rather than each new idea growing its own
pile of ad-hoc validation, a candidate is handed to one importable module that runs the
checks an honest result has to survive: deflated Sharpe against the number of trials
actually run (`deflated_sharpe`), the probability of backtest overfitting via CSCV
(`cscv_pbo`), a mirrored control (`mirror_test`), era-stability splits (`regime_split`),
leave-one-instrument-out (`leave_one_out`), signal-overlap auditing (`overlap_audit`),
tradability limits (`tradability`), and the same rule re-scored at 0-5x cost
(`cost_sensitivity`).

`research/test_gauntlet.py` is its self-check. It plants known bugs in synthetic data and
confirms that the checks catch them. It needs no market data and takes a few seconds:

```
python -m pip install -r requirements.txt
python research/test_gauntlet.py
```

It is a plain script, not a pytest suite. A good run ends with `SELF-TEST PASSED`.

## What the log covers

- **Crypto perpetuals** — cross-sectional mean reversion, funding-regime conditioning,
  liquidation-driven gates, crowding measures taken directly off the tape, venue and
  execution cost measurement, maker-vs-taker adverse selection.
- **Prop-firm futures and CFDs** — gap fade, opening-range and session-direction families,
  and intraday momentum, scored at measured live costs rather than modeled ones, which is
  what killed several otherwise attractive results.
- **Structural / non-forecast lanes** — DEX basis and prediction-market parity, screened as
  data-collection programs before any return claim.

## Recurring lessons

Reading the findings in bulk, the same failure modes keep reappearing:

- An edge that survives modeled costs frequently dies at measured ones. Cost calibration is
  not a detail applied at the end; it decides the answer.
- Full-sample statistics hide era instability. A result that is positive overall and negative
  in two of four years is not one edge, it is two regimes.
- Selecting a parameter that looks like a plateau in-sample is often selecting a lone spike
  whose neighbours were never scored on unseen data.
- A metric that improves when a weak leg is added usually measures trade density, not skill.
- Long-only signals need a beta-matched, time-in-market-matched control before their
  returns mean anything.

## Scope of this repository

This is the research record, plus the test harness. The market data, the individual study
scripts, the raw result files, the trading code and all credentials are not included, so many
file names mentioned in the notes are not here. Older working notes are in `docs/archive/`.

Two strategies described here ran live: the index, gold and oil gap book on a prop firm account,
and a small crypto perpetuals account. The gap book has been closed and the crypto account
paused. The notes include their rules, thresholds and parts of the sizing.

Backtested and paper figures are exactly that. Nothing here is a return claim, a recommendation,
or investment advice.
