# Carbon Plan: `cs` Client Hardening (2026-12-27)

## Repository & Scope
- Repository: `ormastes/simple-caret-suite` (base `main` at `3e07360`)
- Branch: `work/cs-client-hardening-20261227`
- Target: client-side security, transport safety, request-smuggling defense, CLI hardening, and removal of hardcoded secrets across the `cs` client surface.

## Concrete Findings & Fixes

| # | Area | Finding | Fix |
|---|------|---------|-----|
| 1 | `cs_client_hardening_v1.spl` | Validation, constant-time compare, URL policy, redaction, and CLI env checks were missing or duplicated. | Added pure-leaf module with zero heavy imports (`app.io.mod` / `src/os` / `rt_*` free) exporting shared fail-closed validators, bounded UTF-8-safe secret redaction, JSON escaper, and HTTP status parser. |
| 2 | `cs_client_v1.spl` | Unvalidated URLs allowed plaintext remote HTTP bearer transmission and malformed URLs; unvalidated header values (`bearer_token`, `X-Caret-Server`, `X-Caret-Account`, `X-Caret-Device`, `Idempotency-Key`) allowed CRLF injection; raw path/query interpolation allowed traversal; `cs_client_server_action_v1` concatenated raw JSON; errors echoed unredacted/unbounded bodies; `_bearer_ok` used non-constant-time comparison; no response size cap. | Wired every client endpoint through URL validation (loopback-only for `slang`, TLS required for non-loopback unless `allow_insecure_remote_http=true`), CRLF-checked headers, path/query/route/event-format allowlists, `jo1(jp("action", js(...)))`, constant-time bearer check, `timeout_ms` clamping, `max_response_bytes` cap (default 4 MiB), and redacted/512B-bounded errors. |
| 3 | `loopback_http_v1.spl` | Accepted duplicate or non-numeric `Content-Length`, ignored `Transfer-Encoding` (smuggling), silently truncated headers past 64, accepted arbitrary methods/paths, and emitted unvalidated `Content-Type` / `extra_headers`. | Added `loopback_http_parse_request_line_v1`, `loopback_http_parse_headers_v1`, and `loopback_http_read_request_v1` enforcing HTTP method allowlist, `/` path check, `431` on >64 headers, `501` on `Transfer-Encoding`, `400` on duplicate/invalid `Content-Length`, `413` on >1 MiB body, and CRLF-safe response headers. |
| 4 | `agy_cli.spl` | `agy_cli_send` used unbounded `process_run`; `agy_cli_host_runner` passed unvalidated `exe` / `env_pairs` to `env`; `complete_agy_process` returned unredacted/unbounded `stderr`. | Validated `exe` (no leading `-`, no `=`, no control chars) and `env_pairs` (`[A-Za-z_][A-Za-z0-9_]*`, no `\0`/`\r`/`\n`), replaced `process_run` with `process_run_timeout(..., 60000)`, and redacted/bounded `stderr`. |
| 5 | `cs_main.spl` & `a2ui/cs_session_store.spl` | Hardcoded `"caret_session_local_secret_2026"` in 5 sites; `--monitor`/`--screen` interpolated unvalidated `target`; `_cs_http_client_request` ignored HTTP status codes, allowed CRLF/duplicate `Content-Length`, and silently dropped >16 MiB bodies; `cs_run_control_server` used raw `native_http_read_request`, lacked optional `CS_CONTROL_TOKEN` bearer auth, and did not JSON-escape `d.session` in `/api/ready`. | Replaced all 5 hardcoded secrets with per-session SHA-256 derived secrets from monotonic/unix micros; validated `--monitor`/`--screen` target query values; hardened `_cs_http_client_request` (method/path check, status parsing, non-2xx errors with redaction, 4 MiB cap, duplicate `Content-Length` rejection, optional `CS_CONTROL_TOKEN`); switched `cs_run_control_server` to `loopback_http_read_request_v1`, added optional `CS_CONTROL_TOKEN` auth (keeping `/api/ready` unauthenticated), and JSON-escaped `d.session`. |

## Memory-Safe Verification Strategy
- Pre-check `free -h` (`MemAvailable >= 15 GiB`).
- Compile every modified/added `.spl` file via pure-Simple `simple compile --format=smf`.
- Build and run a lightweight leaf native verification binary (`--threads 1`, `< 2 GiB` RSS) exercising `cs_client_hardening_v1`, `loopback_http_v1`, and a live TCP smoke probe against running `simple-cs-server` on `127.0.0.1:8317`.
- Run repo audits (`check-no-phased-build-scripts.shs`, `doc/06_spec` `.spl` check, hardcoded secret grep, direct `rt_*` grep).
