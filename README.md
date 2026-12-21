# Quant research log

A public record of systematic trading research: pre-registrations, findings, and the
decisions that followed from them. Most of what is here is **negative results** — hypotheses
that were specified in advance, tested once, and rejected.

That is the point. A research log that only contains winners is a log with survivorship
bias baked into it. This one keeps the losers, with the numbers that killed them.

## How the process works

Every idea moves through the same three steps, and the artifacts for each step are in this
repository:

1. **Pre-registration** (`*_PREREG_*.md`) — the hypothesis, the exact data window, the cost
   model, and the decision rule are all frozen *before* any return is computed. The rule
   names its own kill conditions. This is what stops a p-hacked result from being written up
   as a discovery after the fact.
2. **Findings** (`*_FINDINGS_*.md`) — what the frozen rule returned, including when it
   returned "no". Where a finding overturned an earlier one, the correction is written into
   the file rather than replacing it silently.
3. **Decision** (`docs/adr/`, `docs/decisions/`) — the resulting call, and what was ruled out
   by it.

Reviews that depend on elapsed time carry an explicit `earliest_review_utc`, and the script
that evaluates them refuses to produce a formal verdict before that date — it labels an early
run `NOT_DUE_UNTIL_<date>__preview:`. Wanting an answer early is not a reason to have one.

## The overfitting harness

`research/gauntlet.py` is the shared test battery. Rather than each new idea growing its own
pile of ad-hoc validation, a candidate is handed to one importable module that runs the
checks an honest result has to survive: deflated Sharpe against the number of trials
actually run (`deflated_sharpe`), the probability of backtest overfitting via CSCV
(`cscv_pbo`), a mirrored control (`mirror_test`), era-stability splits (`regime_split`),
leave-one-instrument-out (`leave_one_out`), signal-overlap auditing (`overlap_audit`),
tradability limits (`tradability`), and the same rule re-scored at 0-5x cost
(`cost_sensitivity`).

`research/test_gauntlet.py` is its self-check.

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

This is the **research record only**. Live trading configuration, position sizing, venue
credentials, deployment and infrastructure, and the parameters of any deployed strategy are
deliberately not published here and are not recoverable from these documents. Backtested and
paper figures are exactly that; nothing here is a return claim, a recommendation, or
investment advice.
