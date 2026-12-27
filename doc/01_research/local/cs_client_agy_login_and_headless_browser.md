# Local Research: `agy` CLI Login, `usage --json`, and Headless Simple Browser Handoff

Date: 2026-12-27
Host: Linux x86_64 (`DISPLAY=<unset>`, `WAYLAND_DISPLAY=<unset>`)
SDK contract PR: `ormastes/simple#21545` (merged to `release/1.0.0`)

## Observed Live `agy` CLI Capabilities (`/home/yoon/.local/bin/agy`)

| Command | Observed Behavior |
|---|---|
| `agy login --status` | Exit `0` when signed in (`Signed in as ormastesqq@gmail.com (Google OAuth).`), exit `1` otherwise. No model turn. |
| `agy login --no-browser` | Prints Google OAuth 2.0 PKCE URL (`https://accounts.google.com/o/oauth2/auth?...&code_challenge=...&code_challenge_method=S256&redirect_uri=https%3A%2F%2Fantigravity.google%2Foauth-callback&...&state=...`) and prompts on stdin: `"Paste the authorization code (or full callback URL) and press Enter:"`. |
| `agy usage --json` | Returns JSON with `num_turns: 0` and `command.data.groups[].buckets[]` containing `id`, `name`, `window` (`weekly`/`5h`), `remaining_fraction` (`0..1`), and optional `reset_time` (ISO-8601 UTC). |
| `agy logout` | Signs out and clears saved credentials in the active credential namespace (`HOME` / `XDG_CONFIG_HOME` / keyring). Must NEVER be invoked on host `/home/yoon` without explicit `--force-host-home`. |
| `agy -p <prompt> --output-format text --disable-slash-commands [--model M] [--mode accept-edits]` | Non-interactive prompt execution. |

## Information vs. Human Action Required
- **Existing valid native session:** Provider + host (both defaultable) is enough for unattended execution (`cs agy --account personal --non-interactive`).
- **Fresh consumer subscription login:** Email and plan label alone cannot authorize access. Account holder must open the OAuth URL in a user-controlled external browser, select the account/plan/project, approve consent (including MFA/passkey/CAPTCHA if prompted), and paste the returned authorization code/callback URL into the waiting private PTY.
- **Headless Simple Browser role:** Displays handoff, progress, and cancellation UI without requiring `DISPLAY`/`WAYLAND_DISPLAY`. Per Google OAuth policies, developer-controlled embedded browsers MUST NOT host Google credentials/MFA/consent.
- **Concurrent multi-account AGY separation:** A separate `HOME` alone is insufficient if a host keyring socket is shared. Concurrent AGY accounts require `worker`, `container`, or `dedicated_user` isolation.

## Provider Matrix (Extension Plan)
| Provider | Env Isolation | Status / Quota | Notes |
|---|---|---|---|
| `agy` | `HOME`, `XDG_CONFIG_HOME`, optional `GOOGLE_APPLICATION_CREDENTIALS` | `agy login --status`, `agy usage --json` | Host keyring risk -> enforce worker/container isolation for concurrent accounts |
| `codex` | `CODEX_HOME` | App-server `account/read`, `account/rateLimits/read` | `login status` alone is presence evidence |
| `claude` | `CLAUDE_CONFIG_DIR` | `claude auth status --json` | Separate login expiration vs quota reset |
| `kimi` | `KIMI_CODE_HOME`, `KIMI_HOME`, `HOME` | Native `/status` & `/usage` | Region-aware (`--region`) |
| `gemini` | `HOME`, `XDG_CONFIG_HOME`, optional `GOOGLE_APPLICATION_CREDENTIALS` | Enterprise/API project | Route consumer users to AGY with agreement |
| `slang` | Endpoint / runtime handle | `GET /health`, `GET /v1/models`, optional `--generate` | No consumer OAuth; subscription is N/A |
