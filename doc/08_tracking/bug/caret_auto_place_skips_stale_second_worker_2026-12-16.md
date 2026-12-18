# auto_place never probes: a stale second worker process is skipped

- **Id:** caret_auto_place_skips_stale_second_worker_2026-12-16
- **Severity:** P3
- **Status:** closed (fixed)
- **Found by:** lane R1, 2026-12-16

## Symptom

A second worker process (loopback only) has no heartbeat push; only the
controller's live probe refreshes it. `launch-plan` probes a plan that names
its `workerId`, but an `autoPlace` plan walks the candidates in
`caret_registry_prepare_launch_v1` (`caret_worker_dispatch_v1.spl:649`) with
no probe, so a live worker that was not probed in the last 60 s is
`worker-stale` and skipped.

## Fix direction

A background probe loop, or a deadline-bounded probe of candidates (see
`caret_launch_plan_live_probe_no_deadline_2026-12-16`). Design, not a local fix.

## Fix log

- 2026-12-16 lane T4 (legacy copy on release/1.0.0; shard left as migrated;
  design ruling from the T4 review: probe on demand with a total cap, no
  background loop): launch-plan for an autoPlace plan (no workerId) now calls
  `_orch_caret_auto_place_probe_v1` before placement. It live-probes, in
  `caret_registry_prepare_launch_v1` order and only ahead of the first
  already-eligible worker, the remote candidates that fail only on liveness
  and pass `_caret_check_worker_eligible_ignoring_liveness_v1`
  (`caret_registry_auto_place_probe_candidates_v1`), each with
  min(3000 ms, time left) under a 6000 ms total cap, stopping at the first that
  becomes eligible. Red->green in CSO-05: a never-accepting first candidate
  plus a live stale second places on the second in under 7 s; all dead ->
  `worker-no-eligible-host` in under 7 s (10/12 -> 12/12).

## Windows Verification Receipt (2026-12-18)

- **Host / Env:** `windows_x86_64` (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce` overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76` (`origin/release/1.0.0`)
- **Spec:** `test/02_integration/app/orchestrator/cso_05_worker_routing_receipts_quota_spec.spl` -> `SPEC FILE VERDICT: test/02_integration/app/orchestrator/cso_05_worker_routing_receipts_quota_spec.spl outcome=OK declared>=12 executed=12 passed=12 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 12 total, 12 passed, 0 failed`).
- **Closure:** Closed as `fixed` under Tracking v2 §9 (`allowed_common_global`, `applicability=common`, `confidence=reviewed`).
