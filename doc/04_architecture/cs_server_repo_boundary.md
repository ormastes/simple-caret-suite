# ADR: Standalone Repository Boundary for `simple-cs-server`

> **Master Architecture:** See [`caret_suite_mdsoc_plus_architecture.md`](caret_suite_mdsoc_plus_architecture.md) for the full Caret Suite MDSOC+ layer/dimension map (`src/app/cs_server/` stays strictly GUI/TUI/GPU-free).

- Status: Proposed (staged in-tree as `src/app/cs_server/` + `packages/simple-cs-server/package.sdn`)
- Date: 2026-12-26
- Context: Sky Dive §7 & Caret Suite multi-client / multi-backend server gateway

## Decision

Keep `cs_server` inside `ormastes/simple-caret-suite` for the initial cutover as an isolated, GUI-free suite member (`packages/simple-cs-server/package.sdn`), with an explicit contract boundary so it can be split into `ormastes/simple-cs-server` with minimal churn once multi-device deployment stabilizes.

## Why a separate repository makes sense

1. **Deployment & security blast radius**: A client (`simple-caret`) runs directly on developer laptops with TUI/GUI/editor code. `cs_server` runs as a headless service managing access grants, principal token digests, backend registrations, and provider accounts across multiple clients.
2. **Dependency closure**: `cs_server` stays compact (~180 modules) with zero GUI, Skia, GPU, CUDA, Vulkan, or Office dependencies. Splitting repos enforces that boundary in CI.
3. **Independent release cadence**: Server policy/ACL fixes and backend adapters ship without cutting a desktop Caret release.

## Dependency boundary

| Allowed | Forbidden |
|---|---|
| `std.common.contracts.provider_cli.*` | `app.llm_caret.cs_main`, `cs_dashboard`, `cs_gui*` |
| `std.common.crypto.sha256` | `std.gc_async_mut.slang.*` (GPU/CUDA/Vulkan) |
| `app.llm_caret.loopback_http_v1` (`std.nogc_sync_mut.io.tcp`), `http_client_core` | `std.nogc_sync_mut.http_server.*`, `app.editor.*`, `app.office.*`, Skia/Winit |
| `app.llm_caret.auth.subscription_store_v1`, `account_usage_v1` | Raw `rt_env_get` / `rt_process_run*` |
| `app.llm_caret.agy_cli`, `codex_cli`, `openai_compat`, `model_catalog_v1` | Storing plaintext bearer tokens or API keys |

## Security invariants

- Bearer tokens and single-use pairing codes are hashed with SHA-256 before storage; plaintext tokens never hit disk.
- Memory-only login approval inbox (`approvals_v1.spl`) keeps private challenge URLs and user codes out of disk stores, logs, and shared `/cs/v1/approvals` listings, enforcing single-winner claims and generation invalidation on logout.
- Default-deny ACLs with fine-grained scopes (`accounts.read/manage`, `approvals.respond`, `usage.read`, `servers.read/manage`, `config.manage`, `models.read`, `inference.run`); enabled `member` requires both the route scope and an explicit grant matching `server_id` (or `*`) and `account_id` (or `*`).
- Policy revisions use `If-Match` optimistic concurrency; `/cs/v1/config/validate` runs dry-run without side effects and `/cs/v1/config/rollback` restores the prior snapshot under a new incremented revision.
- `POST /v1/chat/completions` supports `Idempotency-Key` bound to principal, server, revision, and request digest (`409 idempotency_conflict` on divergent payloads).
- `POST /cs/v1/accounts/<id>/verify` refuses synthetic caller-supplied status/exit-code confirmation (`CS-03`).
- All SDN stores (`policy.sdn`, `subscriptions.sdn`, `subscriptions.sdn.usage.sdn`) fail closed on unreadable, empty, corrupt, or directory paths and persist atomically with `0600` permissions.
- Local `slang_local_http` backends must bind loopback unless explicitly widened later; remote `openai_compat` backends require `lan_permitted: true` and non-empty `trust_ref`.
- CLI backends (`agy`, `claude`, `codex`, `opencode`) run via their canonical Caret adapters with isolated per-account env plans (`HOME`/`XDG_CONFIG_HOME`, `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `CARET_SUBSCRIPTION_ID`).
- Minimal server-rendered setup console (`GET /`, `GET /setup`) sets `Cache-Control: no-store`, `X-Frame-Options: DENY`, `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'`, and exposes zero secrets.

## Extraction checklist (when splitting to `ormastes/simple-cs-server`)

1. Publish shared contract slice (`subscription_store_v1`, `account_usage_v1`, `agy_cli`, `codex_cli`, `openai_compat`, `model_catalog_v1`) as a pinned package or SDK module.
2. Move `src/app/cs_server/`, `packages/simple-cs-server/`, and `test/01_unit/app/cs_server/` to `ormastes/simple-cs-server`.
3. Add a separate release workflow and Linux/macOS binary bundle for `simple-cs-server`.
4. Keep `simple-caret`'s `cs_client_v1.spl` speaking only the versioned `/v1/*` HTTP contract so client and server upgrade independently.
