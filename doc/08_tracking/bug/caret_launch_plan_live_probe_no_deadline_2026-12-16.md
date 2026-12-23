# launch-plan's pre-placement live probe has no overall deadline

- **Id:** caret_launch_plan_live_probe_no_deadline_2026-12-16
- **Severity:** P3
- **Status:** closed (fixed)
- **Found by:** lane R1 Fable review, 2026-12-16

## Symptom

`launch-plan` naming a stale or lease-expired second worker probes it
synchronously (`caret_session_service_v1.spl:681` ->
`_orch_caret_live_probe_worker_v1` -> `caret_worker_rpc_call_v1`,
`caret_worker_dispatch_v1.spl:985-988`: 10 s connect, then 10 s per read and
write). The serve loop is single-threaded, so a hung worker blocks every other
request, and the cs client (`caret_session_protocol_v1.spl:174-177`, 10 s read)
reports a client timeout instead of `worker-stale`.

## Fix direction

A probe deadline below the client read timeout, or an asynchronous probe.
Not reproduced live (the live spec's worker answers promptly).

## Fix log

- 2026-12-16 lane T4 (legacy copy on release/1.0.0; shard left as migrated):
  `_orch_caret_live_probe_worker_v1` now calls the new
  `caret_worker_rpc_call_within_v1` with one 3000 ms budget
  (`ORCH_CARET_LIVE_PROBE_BUDGET_MS_V1`) shared by connect, write and every
  frame-line read (read timeout shrunk to the time remaining, clock re-checked
  per line). A timed-out probe is not live; reservations survive. Red->green in
  CSO-05 "bounds the pre-placement live probe of a worker that accepts and
  never answers": 8/9 (probe took ~10 s) -> 9/9. Other RPC callers keep their
  10 s per-operation timeouts.

## Windows Verification Receipt (2026-12-18)

- **Host / Env:** `windows_x86_64` (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce` overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76` (`origin/release/1.0.0`)
- **Integration Spec:** `test/02_integration/app/orchestrator/cso_05_worker_routing_receipts_quota_spec.spl` -> `SPEC FILE VERDICT: test/02_integration/app/orchestrator/cso_05_worker_routing_receipts_quota_spec.spl outcome=OK declared>=12 executed=12 passed=12 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 12 total, 12 passed, 0 failed`).
- **Primary Live System Spec:** `test/03_system/app/llm_caret/cs_orchestrator_second_worker_live_spec.spl` -> `SPEC FILE VERDICT: test/03_system/app/llm_caret/cs_orchestrator_second_worker_live_spec.spl outcome=BLOCKED declared>=1 executed=1 passed=0 failed=0 in_development=0 blocked=1 dropped=0` (`BLOCKED: needs /proc to tell an exited (zombie) worker from a live one`).
- **Status:** Kept `fix-implemented-verification-pending` pending Linux/POSIX host run of `cs_orchestrator_second_worker_live_spec.spl`.

## Linux verification (2026-12-23)

CSO-05 12/12, the live second-worker spec 1/1 and
`caret_launch_plan_probe_deadline_spec` 1/1 pass on Linux aarch64. The last one
fails when the probe has no deadline. The fix landed earlier, in `49896be`. See
`doc/08_tracking/evidence/bugclose_s2_2026-12-23.md`.
