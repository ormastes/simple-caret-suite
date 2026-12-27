# Unified Carbon Plan — SCV + CS / CS Server + Container / Orchestrator (2026-12-26)

**Date:** 2026-12-26 (KST)
**Repository:** `ormastes/simple-caret-suite`
**Worktree / Branch:** `/home/yoon/dev/skydive-unified-20261226` · `work/skydive-unified-scv-cs-orch-20261226`
**Merge Commit:** `9e1427d` (clean `--no-ff` merge of `f8ecb67` + `f1fbc7f`, **0 file conflicts**)

## 1. Unified Session Merge Matrix

| Session | Source Commit / PRs | Status | Key Modules |
|---|---|---|---|
| **SCV Signed CI** | `d43780a` / `aeb0202` (PRs #68, #71, #72, #73, #75) | Included via `f8ecb67` | `src/app/scv/gateway_{ci_service,ci_commands,ci_attestation,ci_boundary,ci_runner,ci_store,publish_queue_worker,publish_queue_commands}_v1.spl` |
| **ORCH / Container Server** | `481a66b` / `f8ecb67` (PRs #69, #70, #74, #76; `ormastes/simple` PR #21078) | Included via `f8ecb67` | `src/app/orchestrator/{worker_auto_serve,worker_auto_agent,worker_auto_channel,caret_pane_mux,caret_session_frame,caret_session_protocol}_v1.spl`, `src/app/llm_caret/cs_container_direct_v1.spl` |
| **CS Local-First & CS Server** | `f934fa4..f1fbc7f` (`work/skydive-cs-local-first-sessions-20261226`) | Merged at `9e1427d` | `src/app/cs_server/{access_policy,approvals,router,http_server}_v1.spl`, `main.spl`, `src/app/llm_caret/{loopback_http,slang_llm_server,cs_client,cs_profile_workflow}_v1.spl`, `agy_cli.spl`, `model_catalog_v1.spl`, `auth/account_usage_v1.spl` |

## 2. Zero-Duplication Ownership Boundaries

- **`src/app/scv/`** owns signed Ed25519 CI attestation, isolated CI runs, `/scv/v2/ci` + `/scv/v2/publish`, and durable publish-queue worker ticks. Kept as its own native binary (`scv-unified`) because it uses `std.nogc_sync_mut.http_server.types.HttpResponse`.
- **`src/app/cs_server/`** and **`src/app/llm_caret/`** own CS Server control plane (`/cs/v1/*`, `/v1/*`), Slang local LLM server, isolated CLI harness (`agy`/`claude`/`codex`/`opencode`), model catalog, and local-first account usage. Uses `app.llm_caret.loopback_http_v1` over `std.nogc_sync_mut.io.tcp` to avoid the MIR `HttpResponse` bare-name collision.
- **`src/app/orchestrator/`** owns `worker_auto_serve_v1`, `worker_auto_agent_v1`, `worker_auto_channel_v1`, and `caret_pane_mux_v1`. Note: `src/app/orchestrator/main.spl` imports `remote_run_v1.spl` -> `app.buildrunner.*` (owned by `ormastes/simple`), so the lean standalone native binaries compile `worker_auto_serve_v1.spl` and `worker_auto_agent_v1.spl` directly.

## 3. Cross-Session Pure-Simple Fixes

### 3A. SCV Native Codegen Closure Elimination (Removes Rust Seed Fallback)
1. `src/app/scv/gateway_publish_queue_worker_v1.spl`: replace 7-capture `blocked` closure and `\repository, principal: true` closure with module-level state + top-level `_gwq_blocked_check_v1()` / `_gwq_eligible_all_v1()`.
2. `src/app/scv/gateway_publish_queue_commands_v1.spl`: replace inline eligible/resolve/local-writer-held closures in `scv_gateway_queue_host_command_v1` with top-level `_queue_host_*_v1` functions.
3. `src/app/scv/gateway_ci_service_v1.spl`: replace `\http:` closure in `scv_gateway_ci_combined_router_v1` and `\: scv_sj_lease_is_held(...)` in `scv_gateway_ci_serve_combined_v1` with module-level state + top-level `_ci_combined_dispatch_v1` / `_ci_combined_lease_held_v1`.
4. `src/app/scv/gateway_ci_commands_v1.spl`: replace `\:` credentials closure in `_ci_cmd_client_v1` with module-level `_ci_cmd_client_token_env` + top-level `_ci_cmd_client_credentials_v1`.

### 3B. CS Wave 2 Lane C Hardening
1. `src/app/llm_caret/auth/account_usage_v1.spl`: remove non-atomic `file_write` fallback in `save()`.
2. `src/app/llm_caret/model_catalog_v1.spl`: remove non-atomic `file_write` fallback in `save()`.
3. `src/app/llm_caret/auth/browser_bridge_v1.spl`: add `umask 077` in `login_browser_hook_script_v1` so capture files are created `0600`.
4. `src/app/llm_caret/auth/auth_a2ui_surface_v1.spl`: redact raw `challenge_url` and `device_code` on shared `/view/auth/*` surface to `"[redacted — claim via private approval]"`.

## 4. Live Multi-Pane `tmux` Verification Architecture (`skydive-unified-live`)

Fresh loopback ports (preserving `18412`, `24321`, `24322`, `36011`, tmux `0`, and tmux `skydive-scv-live`):

| Pane | Process | Endpoint / Role | Pass Marker |
|---|---|---|---|
| `0.0` | `scv-unified server` | `http://127.0.0.1:19412` (`/scv/v2/ci`, `/scv/v2/publish`) | Listening, zero panics |
| `0.1` | `cs-unified cs-server` | `http://127.0.0.1:19317` (restart-on-marker loop for live restart persistence) | Listening, survives restart |
| `0.2` | `cs-unified slang-server` + `mock-compat` | `http://127.0.0.1:19721` + `http://127.0.0.1:19722` | Both listening |
| `0.3` | `orch-unified-serve` | `127.0.0.1:19611` (restart-on-marker loop for live revoke/restart persistence) | Listening, survives restart |
| `1.0` | `scv-unified client` | Intake -> run -> Ed25519 sign/verify -> enqueue -> **100% pure-Simple native worker tick** -> `git show-ref` -> live status | `SCV_UNIFIED_LIVE_PASS` |
| `1.1` | `cs-unified client` | `/health`, `/setup` 401/200, pairing + single-winner claim, CS-03/CS-05/CS-06/CS-09, 6-backend chat, live CS server restart persistence | `CS_UNIFIED_LIVE_PASS` |
| `1.2` | `orch-unified-agent` + `orch-unified-client` | Enroll + heartbeat + redacted `auto-roster` + `auto-launch-prepare` -> **real rootless Podman `alpine:3.20` offline L03** -> `auto-launch-receipt` -> single-writer pane mux -> `auto-revoke` + server restart persistence | `ORCH_CONTAINER_UNIFIED_LIVE_PASS` |

## 5. Honest Prerequisite Boundaries

- **Physical LAN SSH (`N01`/`N02`)**: No SSH client keypair or console-pinned peer `known_hosts` exist on this host; NOT mutated.
- **Local GGUF / `libslang_ggml.so`**: Not installed on this host; `slang-server` runs `--hello-fixture` for live chat verification (non-fixture mode returns `503 model_not_runnable`).
- **Live external provider browser OAuth**: Human-gated; isolated CLI stubs prove per-account env isolation without touching `$HOME`.
- **No remote push / PR / merge to `main`**: All work committed locally on `work/skydive-unified-scv-cs-orch-20261226`.
