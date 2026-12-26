# Agent Tasks: CS Server (`ormastes/simple-caret-suite` — Carbon Plan)

**Status:** Wave 1 + Wave 2 (Lanes C & D) Completed (2026-12-27); Wave 3 repo split and external/human-gated prerequisites open.
**Branch / Worktree:** `work/skydive-unified-scv-cs-orch-20261226` at `/home/yoon/dev/skydive-unified-20261226`.
**Base:** `ormastes/simple-caret-suite` `origin/main` (`a84674dfb1f953178ac74614767c4cf71e717601`).
**Repo Boundary ADR:** [cs_server_repo_boundary.md](../../04_architecture/cs_server_repo_boundary.md).

## 1. Carbon Audit Summary

Reviewing the current CS Server and Caret implementation against the 26 Dec 2026 CS Server design proposal surfaced the following P0/P1 items:

### Already Solid
- Memory-only pairing codes (SHA-256), device revocation, redacted `/cs/v1/approvals` listings, single-winner `claim_approval`, and logout generation invalidation in `src/app/cs_server/approvals_v1.spl`.
- `0600` atomic `policy.sdn` persistence (SHA-256 token digests only, zero plaintext tokens on disk), fine-grained scopes, and loopback/LAN/subnet/secret validation in `src/app/cs_server/access_policy_v1.spl`.
- Transport-free reducer covering `/cs/v1/*` and `/v1/*`, `If-Match` concurrency with monotonic rollback, `Idempotency-Key`, strict console security headers, and `--plaintext-development` guard in `src/app/cs_server/router_v1.spl` and `main.spl`.
- GUI/GPU-free `slang_llm_server_v1.spl` with honest `503 model_not_runnable`, isolated `agy_cli.spl`, `MeasuredLocal` usage (`remaining=unknown`), and zero direct `rt_env_get`/`rt_process_run*` calls.

### Root Cause of Live TCP `SIGSEGV` & P0 Fixes Landed in Wave 1
1. **`HttpResponse` MIR bare-name struct collision**: Co-compiling `std.nogc_sync_mut.http_server.types.HttpResponse` (4 fields) with `std.nogc_sync_mut.io.http_client_types.HttpResponse` (5 fields) caused a struct layout mismatch crash on the first HTTP request. Fixed in Wave 1 Lane B by introducing `src/app/llm_caret/loopback_http_v1.spl` directly over `std.nogc_sync_mut.io.tcp` and removing `http_server.*` imports from the CS Server / Slang / client server paths.
2. **Authentication & store safety**: `verify_effective_account_v1` now requires `LoginHandoffStateV1.Authenticated`; `update_profile_status` clears `last_verified_at_ms = 0` on `Idle`/`Failed`/`Cancelled`; `subscription_store_v1.save()` drops non-atomic `file_write` fallbacks; `login_agent_v1.spl` drops `last_verified_at_ms > 0` resurrection and rejects negative JSON status output even on exit 0.
3. **ACL & credential isolation**: `access_policy_v1.authorize_request` no longer lets empty `account_id` bypass account-scoped grants; `router_v1.spl` requires `account_id` for `cli_agy`/`cli_claude`/`cli_codex` and passes `/nonexistent` `HOME`/`XDG_CONFIG_HOME` for anonymous `cli_opencode`.
4. **Privilege boundaries & CS-03**: `POST /v1/accounts/authenticate` is gated behind explicit `allow_fixture_auth` (`--allow-fixture-auth`, default `false`); `POST /cs/v1/accounts/<id>/verify` invokes `cli_runner` + `complete_host_verification`; `POST /cs/v1/accounts/<id>/logout` invokes `logout_argv` and clears `active_by_scope`; non-admins cannot mint `admin`/`*` principals or override `owner_id`; `/accounts/<id>/*` enforces `_can_see_account`; unauthenticated `GET /setup` hides live counts; `Idempotency-Key` hashes `server_id|account_id|body` with bounded collection caps.

## 2. Coordination Rules & Lanes

- **Merge owner:** Root coordinator / user-approved PR to `main` (NO push/merge/repo creation without explicit confirmation).
- **Pure Simple only:** Zero `.sh` fixtures, zero direct `rt_env_get`/`rt_process_run`/`rt_process_run_timeout`, no Rust seed fallback.
- **Stop guard:** Max 6 verify/fix cycles; verify each acceptance criterion once per pass.

| Wave / Lane | Owner | Scope & Owned Files | CS Coverage | Exit Criteria |
|---|---|---|---|---|
| **Wave 1 — Lane A (Core Security & Store P0s)** | Primary branch (`work/skydive-cs-local-first-sessions-20261226`) | `access_policy_v1.spl`, `approvals_v1.spl`, `router_v1.spl`, `subscription_store_v1.spl`, `login_agent_v1.spl` | CS-01, CS-03, CS-04, CS-05, CS-06, CS-07, CS-09, CS-13, CS-14 | Empty-account bypass & host `$HOME` escape closed; `verify_effective_account_v1` enforces `Authenticated`; `last_verified_at_ms` cleared on logout/fail; privilege escalation & `/setup` leak closed; bounded inboxes. |
| **Wave 1 — Lane B (Loopback TCP HTTP & Live E2E)** | Primary branch (`work/skydive-cs-local-first-sessions-20261226`) | `loopback_http_v1.spl`, `http_server_v1.spl`, `cs_server/main.spl`, `slang_llm_server_v1.spl`, `cs_client_v1.spl`, `test/01_unit/app/cs_server/*`, `test/03_system/app/cs_server/*` | CS-02, CS-08, CS-10, CS-11, CS-12, CS-15 | Zero `HttpResponse` MIR struct collision; real multi-process TCP loopback E2E across all 6 backends + restart persistence green. |
| **Wave 2 — Lane C (Pre-Console TUI/A2UI & Hook Hardening)** | Completed (2026-12-27) | `cs_main.spl`, `browser_bridge_v1.spl`, `auth_a2ui_surface_v1.spl`, `account_usage_v1.spl`, `model_catalog_v1.spl` | CS-03, CS-13 (desktop/A2UI parity) + Pre-Console items 1, 3, 4, 5, 6 | `_cs_step` fails closed on corrupt `subscriptions.sdn`; `--exit-code` gated behind fixture flag; `$BROWSER` hook `umask 077` + `login_browser_hook_consume_v1` single-read unlink; redacted `challenge_url`/`device_code` in A2UI & 6-field `ResourceDescriptor`; per-boot SHA-256 A2UI secret; atomic-only usage/catalog stores. |
| **Wave 2 — Lane D (Multi-Turn Chat, SSE, Ops/Events/Sessions, Policy & CLI Qualify)** | Completed (2026-12-27) | `router_v1.spl`, `slang_llm_server_v1.spl`, `http_server_v1.spl`, `cs_client_v1.spl`, `operations_v1.spl`, `policy_v1_sdn.spl`, `provider_caps_v1.spl` | CS-08, CS-11, CS-12, CS-15 (full fidelity) | Full `messages[]`, `max_tokens`, `temperature` forwarded; `stream: true` returns `422 capability_unavailable` when `stream_mode == "none"` or SSE when `buffered`/`live`; `GET /cs/v1/operations/<id>`, redacted `GET /cs/v1/events` (JSON & SSE), immutable `SessionBindingV1` (`create`/`resume`/logout-`409`/`cancel`), readiness-filtered `GET /v1/models`, Section 8 `cs_server.sdn` strict decoder, and read-only `--version` CLI qualifier. |
| **Wave 3 — Lane E (`ormastes/simple-cs-server` Extraction)** | Merge owner + release reviewer | Extract `src/app/cs_server/`, `packages/simple-cs-server/`, `test/*/app/cs_server/` | CS-16 | Wave 1+2 specs 100% green; closure audit proves zero GUI/Skia/GPU/Office/`cs_main` edges; `cs_client_v1` strictly wire JSON/SDN; explicit user approval for remote repo creation. |

## 3. CS-01 .. CS-16 Coverage Matrix

| ID | Summary | Status |
|---|---|---|
| CS-01 | Loopback-first / explicit plaintext capability, SHA-256 bearer auth | Wave 1 |
| CS-02 | Private `0600` atomic SDN stores, fail-closed load/save | Wave 1 (+ usage/catalog fallback removal in Wave 2) |
| CS-03 | No synthetic confirmation; host-adapter-only verification | Wave 1 (`cs_server`) / Wave 2 (`cs_main`) |
| CS-04 | Single-use pairing codes & single-winner device claim | Wave 1 |
| CS-05 | Logout generation bump, CLI signout, no stale `Authenticated` resurrection | Wave 1 |
| CS-06 | `If-Match` policy revision concurrency, dry-run `validate`, monotonic `rollback` | Wave 1 |
| CS-07 | Honest `MeasuredLocal` usage & `remaining=unknown`, zero prompt logging | Wave 1 |
| CS-08 | Local `slang` loopback runner, honest `503 model_not_runnable` vs `--hello-fixture` | Wave 1 |
| CS-09 | Fine-grained scopes + `Idempotency-Key` (`server_id|account_id|body`) | Wave 1 |
| CS-10 | LAN/remote `openai_compat` requires `lan_permitted` + `trust_ref`, no subnet probe | Wave 1 |
| CS-11 | Per-account CLI env isolation across `agy`, `claude`, `codex`, `opencode` | Wave 1 |
| CS-12 | No silent fallback or auto-switching accounts on error/limit | Wave 1 |
| CS-13 | Redacted shared listings & strict console headers / gated `/setup` | Wave 1 (`cs_server`) / Wave 2 (A2UI/hook) |
| CS-14 | Immediate access revocation persisted across restart | Wave 1 |
| CS-15 | GUI-free, GPU-free compact server dependency closure | Wave 1 |
| CS-16 | Staged suite member ready for `ormastes/simple-cs-server` split | Staged (gated on Wave 3) |

## 4. Verification Matrix & Honest Prerequisites

1. **Static hygiene & closure audit:** zero `rt_env_get`/`rt_process_run*` across touched/new files; zero `cs_main`, `cs_dashboard`, `cs_gui*`, `std.gc_async_mut.slang.*`, or `std.nogc_sync_mut.http_server.*` imports in `src/app/cs_server/**`.
2. **Unit & control-plane system specs:** `cs_local_first_session_profile_spec.spl`, `cs_slang_server_agy_client_spec.spl`, `cs_server_access_and_routing_spec.spl`, `cs_server_live_e2e_system_spec.spl`.
3. **Live multi-process TCP E2E + restart persistence:** loopback `cs_server` + `slang_llm_server` (`--hello-fixture`) + mock `openai_compat` + isolated self-exec CLI subprocesses for `agy`/`claude`/`codex`/`opencode`, then kill & restart `cs_server` on the same `state_dir`.
4. **Honest prerequisites:**
   - Prebuilt `bin/release/x86_64-unknown-linux-gnu/simple` predates `runtime_package_chmod.c` (symlink `src/runtime` or link `runtime_package_chmod.o` when building native binaries).
   - No local GGUF models or `libslang_ggml.so` on this host: non-fixture `slang_llm_server` is verified to return `503 model_not_runnable`.
   - `/home/yoon/.local/bin/agy` (`1.6.4`) is probed read-only; live external provider browser OAuth remains a human-gated check.
