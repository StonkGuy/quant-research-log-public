# Experiment Spec

Use this template before writing research code, result memos, or rerun scripts.
If any mandatory field is missing, the experiment is not ready.

## Header

- experiment_id:
- date_utc:
- owner:
- program: `alpha` or `prop`
- hypothesis_family:
- proposed_status_ceiling:
- predecessor_lanes_consulted:

## Governance Gate

- allowed_under_current_contract: `yes` or `no`
- signed_approval_artifact:
- orthogonality_vs_killed_or_demoted_lanes:
- if_reopen_request:
  - invalidation_memo:
  - bugfix_commit_hash:
  - invalidated_artifact_lineage:

## Mechanism

- market_behavior_measured:
- persistence_rationale:
- why_this_is_new_information:
- why_existing_dead_families_do_not_cover_this:

## Non-Goals

- what_this_experiment_will_not_change:
- commercialization_claims: `forbidden_until_verdict`
- live_or_paid_use: `forbidden`

## Data Contract

- logical_symbols:
- venue_research_source:
- venue_runtime_source:
- datasets_required:
- timeframe_decision_clock:
- lower_timeframe_inputs:
- publication_or_arrival_lag:
- frozen_or_sacred_windows_touched: `yes` or `no`

## Causality Plan

- final_signal_shift:
- rolling_window_discipline:
- normalization_discipline:
- join_timing_rule:
- feature_availability_assertion:
- break_the_pipeline_expected_behavior:
- randomized_timestamp_expected_behavior:

## Cost And Risk Contract

- fee_model:
- slippage_model:
- funding_model:
- leverage_or_risk_caps:
- quarter_kelly_expectation:

## Split Plan

- train_window:
- validation_window:
- forward_window:
- walk_forward_scheme:
- sacred_test_exposure: `none` or explicit artifact path

## Bounded Search

- max_variants:
- parameter_grid:
- why_each_parameter_exists:
- what_would_make_this_an_illegal_sweep:

## Acceptance Bar

- required_label_set:
  - `DEPLOYABLE`
  - `PAPER TRADE ONLY`
  - `PROP ONLY`
  - `RESEARCH ONLY`
  - `KILL`
- numeric_acceptance_rules:
- trade_count_floor:
- stability_requirement:
- audit_requirement:
- cost_stress_requirement:

## Kill Criteria

- hard_kill_conditions:
- demotion_conditions:
- stale_or_noninformative_conditions:

## Required Artifacts

- result_markdown:
- result_json:
- summary_csv:
- artifact_hashes:
- decision_or_adr_target:
- negative_registry_key_if_negative:

## Final Verdict Block

- verdict_label:
- verdict_code:
- promotable: `yes` or `no`
- approved_next_action:
- explicit_bans_after_completion:
