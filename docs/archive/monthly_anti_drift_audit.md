# Monthly Anti-Drift Audit

Artifact Version: `2026-03-13.1`
Verdict: `blocked_by_state_conflict`
State Version: `2026-03-31.2`
Error Count: `4`

## Checks

- `current_state_contract` | `fail`
  - `source_report_hash_mismatch: expected e9d36e8685e8fa5cfbfa77202c7d7f9cf6f6f98b80be26cdc55ace8901f0f8f7 got 7cb8c4c71bc8ef4cfc38b4a261c551dbb38ae6f1a6852180145661108a9928ad`
- `management_artifacts` | `fail`
  - `check_exception:ModuleNotFoundError:No module named 'matplotlib'`
- `negative_evidence_registry` | `pass`
- `alpha_runtime_registries` | `fail`
  - `check_exception:ModuleNotFoundError:No module named 'matplotlib'`
- `prop_maintenance_policy` | `pass`
- `alpha_golden_benchmarks` | `fail`
  - `check_exception:ModuleNotFoundError:No module named 'matplotlib'`
- `stale_active_queue` | `pass`
- `closed_overlay_lane_guard` | `pass`
- `prop_mode_guard` | `pass`

