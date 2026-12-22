# Knowledge Reinforcement - 2026-05-14

## Scope

This note records a learning-first pass over the current private trading repository.
It is not a strategy-selection run, not a wrapper optimization, and not a final
test reopen. No parameter search was performed.

## Current Repo Shape

- The live codebase is a broad research/runtime system with core modules for
  data intake, feature construction, backtesting, walk-forward validation,
  lookahead audits, risk, prop wrappers, paper trading, monitoring, governance,
  and many cycle-specific research scripts.
- Recent cycle history through Cycle 228 is mostly `alpha_not_proven` or
  `alpha_weak`. The latest recorded crypto VIX/liquidity interaction was
  rejected after validation strength failed to survive holdout.
- `backtest/metrics.py` already includes Deflated Sharpe Ratio and Probability
  of Backtest Overfitting helpers. The main gap is consistent use in cycle
  closeouts and candidate promotion gates, not absence of the metrics.
- `backtest/walk_forward.py` supports temporal rolling/expanding splits with
  purge and embargo parameters. `backtest/cpcv.py` now adds a small first-class
  CPCV audit helper with chronological groups, purge/embargo support, PBO,
  DSR, tested-config counts, and per-candidate summary tables.
- `backtest/audit.py` already covers extra-lag break tests, randomized-return
  timing collapse tests, and feature shift equality checks.
- `backtest/costs.py` has static fee/slippage and square-root impact helpers.
  It does not yet model current-book tail liquidity, maker concentration, or
  forward-looking liquidation execution stress.

## Cleanup Boundary

- Removed project-owned generated caches only: non-`.venv` `__pycache__`
  directories and the untracked `tmp_cycle146_smoke/` directory.
- Left `.venv`, `data/`, `results/`, `REPORT/`, and tracked `Scratchpad/`
  files untouched.
- Current `AGENTS.md` (not included in this public copy) says stale `Scratchpad/` mirrors should be deleted rather
  than refreshed, but `git ls-files Scratchpad` reports tracked files. Deleting
  that tree should be a deliberate cleanup cycle with a manifest that verifies
  canonical permanent artifacts in `results/`, `docs/`, `progress.md`, and
  state files before removal.

## Paper Intake

1. Slippage-at-Risk for perps
   - Source: https://arxiv.org/abs/2603.09164
   - Key idea: compute current-order-book slippage quantiles, expected tail
     slippage, aggregate dollar tail slippage, and a concentration adjustment.
   - Repo implication: add a risk/cost diagnostic that rejects candidates whose
     expected trade size would sit in fragile top-of-book or concentrated-maker
     liquidity. Use as a veto/cost stress first, not as an alpha signal.

2. Explainable crypto microstructure features
   - Source: https://arxiv.org/abs/2602.00776
   - Key idea: engineered order-book and trade features show stable predictive
     patterns across Binance Futures perps; conservative tradability checks
     separate taker and maker behavior.
   - Repo implication: if second-level order-book data becomes available, build
     a universal microstructure feature library around imbalance, spread, trade
     pressure, and adverse-selection proxies. Keep it as a separate data-depth
     program because candle-level data is not enough.

3. Funding-rate design and perp pricing
   - Sources: https://arxiv.org/abs/2506.08573,
     https://arxiv.org/abs/2212.06888, https://arxiv.org/abs/2310.11771
   - Key idea: funding is an anchoring mechanism tying perpetual futures to
     target or spot value, and trading costs create practical no-arbitrage
     bounds.
   - Repo implication: stop treating raw funding sign as sufficient. Future
     funding work should model distance from an anchoring/fair-value band, carry
     after borrow/fee/slippage bounds, and funding-path persistence.

4. Order flow and crypto returns
   - Source: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5020002
   - Key idea: international order flow has predictive content for the
     cryptocurrency return cross-section and can dominate fundamentals in
     nonlinear out-of-sample forecasts.
   - Repo implication: a plausible next data program is venue-normalized signed
     flow breadth across major currencies/venues, but it must be separated from
     already-failed candle-only and funding-only branches.

5. On-chain flow forecasting
   - Source: https://arxiv.org/abs/2411.06327
   - Key idea: intraday on-chain flows differ by asset; ETH and USDT flows have
     reported forecasting value, while BTC net inflows are weaker for BTC
     returns.
   - Repo implication: any on-chain branch should be asset-specific and
     lag-aware. A basket-level generic "on-chain bullish" rule is too blunt.

6. Backtest overfitting controls
   - Source: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4778909
   - Key idea: CPCV outperforms simpler walk-forward-style validation in a
     synthetic controlled environment, with lower PBO and stronger DSR behavior.
   - Repo implication: implement CPCV as a first-class validation mode before
     another broad candidate tournament. Existing DSR/PBO helpers should be
     wired into every selection report with the exact number of tested configs.

## Recommended Next Bounded Work

1. Extend CPCV validation from audit helper into promotion gates.
   - Module: `backtest/cpcv.py` plus governance/cycle report helpers.
   - Contract: every multi-candidate selection report should include temporal
     groups only, purge/embargo support, no shuffle, per-candidate OOS return
     paths, PBO, DSR, and config-count reporting.
   - Reason: the helper exists now; the next risk is inconsistent adoption.

2. Add a promotion-gate report helper.
   - Module: `backtest/metrics.py` or `governance/`.
   - Contract: every candidate report must state config count, selection slice,
     audit slice, DSR, PBO when multiple candidates exist, trade count, cost
     stress, and overfit risk.
   - Reason: the repo already has pieces, but repeated cycles can still bury
     multiple-testing risk in bespoke tables.

3. Add Slippage-at-Risk prototype as monitor-only.
   - Module: `backtest/costs.py` plus a small order-book diagnostic module when
     current book snapshots are available.
   - Contract: no alpha use at first; only compute tail slippage and liquidity
     concentration vetoes for proposed order sizes.
   - Reason: the current static/slippage-square-root model misses live
     liquidation/liquidity fragility.

4. Plan, do not ad hoc delete, tracked `Scratchpad/`.
   - Write a manifest mapping each tracked mirror to canonical permanent sources
     before deletion.
   - Do this in its own commit because it affects hundreds of tracked files.

## Guardrails

- Do not use these papers as justification for a broad parameter sweep.
- Do not open final test or retune existing candidates.
- Do not add microstructure features unless the data is actually available with
  causal timestamps and realistic execution assumptions.
- Prefer validation and cost-model hardening before another alpha family.

## Execution Handoff

- Cycle 229 used the new CPCV helper on the six fixed paper-tradable runtime
  candidates. It reported `PBO=0.4667`, `overfit_risk=high`, and made no
  promotion or retiming change.
- Cycle 230 refreshed the fixed 18-candidate daily crypto fresh-forward
  scoreboard through `2026-05-13`. The best row was
  `crypto_daily_stable_velocity_expansion_long` with 2x-cost Sharpe `1.9247`,
  but it remained `fresh_oos_positive_control_weak`; final verdict
  `alpha_not_proven`.
- Practical consequence: current work should harden validation/cost gates and
  data seams before another alpha tournament. The evidence does not justify
  changing the paper control.
