# Feature request: opt-in drain of registered workers on /orchestrator stop

- **Id:** caret_orchestrator_stop_no_drain_opt_in_2026-12-16
- **Severity:** P3 (feature)
- **Status:** closed (fixed)
- **Found by:** lane R1, 2026-12-16, second worker process (loopback only) live run

## Observed

`/orchestrator stop` (`shutdown`, `caret_session_service_v1.spl:1306`) stops
only the controller. A registered worker process and its agents keep running
until whoever started the worker stops it (live: SIGTERM to the worker ran its
pane cleanup and reaped the agent).

Ruling R-a (Fable, 2026-12-16): this is the correct default; the controller
does not own workers it did not start.

## Request

An explicit opt-in (flag or verb) that drains registered workers and stops
them on controller stop, with a defined shutdown order.

## Fix log

- 2026-12-17 Worker 2B (branch `work/orch-stop-drain-workers-and-win-triage-20261217`):
  implemented opt-in `--drain-workers` on `/orchestrator stop` (`cs_orchestrator_v1.spl`),
  `caret-client <runtime-dir> [--config <file|->] shutdown [--drain-workers]` (`help_v1.spl`),
  and the `shutdown` service handler (`caret_session_service_v1.spl`):
  - Default `shutdown` without flags preserves Ruling R-a unchanged (leaves
    registered external workers `draining == false` and untouched).
  - Unknown/extra arguments fail closed (`shutdown-invalid-args` /
    `usage: /orchestrator stop [--drain-workers]`).
  - `shutdown --drain-workers` selects non-revoked external workers, sorts
    `worker_id` in deterministic ascending lexical order, marks all selected
    workers `draining = true` before any RPC, dispatches framed `shutdown` RPCs
    under a shared `ORCH_CARET_WORKER_DRAIN_CAP_MS_V1 = 6000` ms cap
    (`min(left_ms, 3000)` per worker), records `drainedWorkerOrder` and per-worker
    `drainedWorkers` receipts, and stops the controller last.
  - Verification receipt (Windows overlay `ormastes/simple@283cdc5d3bf`,
    `simple-local-20261205-lazyjit-beta.exe`):
    `test/01_unit/app/orchestrator/caret_orchestrator_stop_drain_workers_spec.spl`
    -> `outcome=OK declared>=4 executed=4 passed=4 failed=0 skipped=0 blocked=0 dropped=0`.
- 2026-12-18 Lane D Windows verification (`simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce`
  overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76`, `simple-local-20261205-lazyjit-beta.exe`,
  `SIMPLE_LIB=src`, `windows_x86_64`):
  `test/01_unit/app/orchestrator/caret_orchestrator_stop_drain_workers_spec.spl` ->
  `SPEC FILE VERDICT: test/01_unit/app/orchestrator/caret_orchestrator_stop_drain_workers_spec.spl outcome=OK declared>=4 executed=4 passed=4 failed=0 skipped=0 blocked=0 dropped=0`
  (`Results: 4 total, 4 passed, 0 failed`). Closed as `fixed` under Tracking v2 §9
  (`allowed_common_global`, `applicability=common`, `confidence=reviewed`).
