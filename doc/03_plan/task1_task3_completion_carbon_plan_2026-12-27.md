# Carbon Plan & Review: Complete Task 1 (SCV CI + GH Bypass) & Task 3 (Orchestrator + Close-Time Image-Temp GC)

Date: 2026-12-27

## Scope
Completes every remaining gap identified in Tasks 1 and 3 on `ormastes/simple-caret-suite` without overlapping heavy builds against pane `%3`'s single-worker `cs` compile.

### Task 1 Fixes & Live GH Bypass Gate
1. **`setsid` detachment across all 3 setup scripts** (`install-scv-server.shs`, `install-orch-server.shs`, `install-cs-server.shs`) so pidfile daemons survive non-interactive subshells.
2. **UTF-8 safe `trusted_keys_invalid` error sanitization** (`_ci_safe_trusted_keys_err_v1` in `src/app/scv/gateway_ci_commands_v1.spl`).
3. **Idempotent `sign-attestation` retry** (`_ci_handle_sign_attestation_v1` in `src/app/scv/gateway_ci_service_v1.spl` returns `200 OK` with the existing unexpired matching attestation instead of `409 Conflict`).
4. **Fail-closed GitHub Actions SCV signed-CI gate:**
   - Public-key-only trust file `.scv/trusted_ci_keys.sdn` (`host-scv-ci-v1`, zero private keys).
   - BASE-only verifier `scripts/ci/verify-scv-attestation.shs` verifying `refs/notes/scv-ci-attest`, exact `scv-ci-tree-v1` SHA-256 over added/modified files, Ed25519 signature over `SCV_CI_ATTESTATION_SIGNATURE_V1\n` + canonical SDN, expiry, and `SCV_CI_ATTEST_POLICY_TOUCHED` fail-closed denial.
   - Wired ahead of `build-and-test` in `.github/workflows/ci.yml`.
   - Followed by a live smoke PR with real SCV-gateway-signed attestation note proving GitHub Actions emits `skip_ci=true` and skips `build-and-test`.

### Task 3 Close-Time Wiring & Live Orchestrator Proof
1. Added backward-compatible `working_image_path: text = ""` (`workingImagePath` in SDN) to `CsContainerSessionRecordV1` in `src/app/llm_caret/cs_container_lifecycle_v1.spl`.
2. `_cs_container_remove_record_v1` auto-detects `rec.working_image_path`, `<attempt_dir>/working-image.tar`, or `<attempt_dir>/working-image` and calls `cs_container_image_quarantine_and_evict_v1(session, img_path, rec.agent_id, 0)` **before** deleting `attempt_dir` — wiring all 9 `cs_dashboard.spl` close/kill/quit sites and `caret_session_service_v1.spl` `cleanup` automatically.
3. Exercised live `simple-orchestrator` (`127.0.0.1:37859`) client→server RPC lifecycle (`status`, `launch`, `inspect`, `cleanup`) and verified `setsid` restart on `scv-gateway-publish`.
