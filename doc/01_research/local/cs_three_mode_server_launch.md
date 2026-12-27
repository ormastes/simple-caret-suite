# Local Research: Three-Mode CS/SCV Server Launch & CS TUI Pane Wrapping

Date: 2026-12-27

## Goal

Support three explicit, predictable launch modes across `cs` and `cs-login` while ensuring interactive tmux panes opened by Caret Suite render the real **Caret Suite (`cs`) TUI** interface hosting the logged-in LLM CLI (not a bare raw `agy` pane).

## Three Execution Modes

| Mode | Identifier | Trigger | Daemon Behavior | Login & Launch Behavior |
|---|---|---|---|---|
| **Mode 1 (DEFAULT)** | `direct_local` | No server flags or env vars (or `--direct` / `--launch-mode=direct`) | Starts **zero** CS/SCV daemons and performs **zero** daemon health probes. | Directly launches the local LLM CLI inside the CS TUI (or `--hello`) using whatever native local login exists (`local_logged_in: true` if signed in locally, native unauthenticated CLI otherwise). |
| **Mode 2** | `specified_server` | `--server <host[:port]|url>`, `--use-cs-server`, `--use-scv-server`, `--launch-mode=specified`, or env `CS_SERVER_ENABLED=1` / `SCV_SERVER_ENABLED=1` / `CS_SERVER_URL` / `SCV_SERVER_URL` | Connects to the **specified** daemon `cs_server` only. Fails closed (`exit 4`) if unreachable. Never silently falls back to Mode 1 or spawns a hidden local daemon. | Runs the shared Server-Managed Pipeline: resolves profile from the server/store context, verifies credential namespace, acquires launch ticket (`exit 3` if `action_required`), and opens the logged-in LLM CLI inside the CS TUI. |
| **Mode 3** | `local_temp_daemon` | `--local-temp-server`, `--local-scv-temp-server`, `--cs-server-auto`, `--launch-mode=local-temp`, or env `CS_LOCAL_TEMP_SERVER=1` / `SCV_LOCAL_TEMP_SERVER=1` | Single-flight auto-starts a **hidden local temporary** `simple-cs-server` daemon (loopback-only `127.0.0.1`, `0700` temp state dir, `flock` lock, `setsid ... 9>&-` FD hygiene, 5-min idle timeout). | Runs the **EXACT SAME** Server-Managed Pipeline as Mode 2 against `http://127.0.0.1:<port>`, including `temp_daemon_pid` in JSON output. |

## Precedence & Conflict Rules

1. Unknown `--launch-mode` value -> fail closed with **exit `2`** (`invalid_launch_mode`).
2. `--direct` combined with any server or local-temp-server flag/env -> fail closed with **exit `2`** (`conflicting_direct_and_server_flags`).
3. Explicit specified server (`--server` / `CS_SERVER_URL` / `SCV_SERVER_URL`) combined with local-temp-server flag/env -> fail closed with **exit `5`** (`conflicting_specified_and_local_temp_server`).
4. Mode 2 unreachable daemon -> fail closed with **exit `4`** (`specified_server_unreachable`); never spawns a local daemon and never redirects locally.

## CS TUI Pane Wrapping Contract

Previously, `cs-login agy --tmux-target <S:W>` split a tmux pane running raw `agy` directly, leaving no visible Caret Suite TUI header, roster, mode indicator, server endpoint, or composer bar.

With `src/app/llm_caret/login/tui.spl`:
- `cs-login agy --tmux-target <S:W>` launches **`cs-login tui`** (forwarding `--account`, `--launch-mode`, `--server`, `--port`, `--state-dir`, `--workdir`, and `CARET_LOGIN_STORE_PATH`) unless `--raw-cli` is explicitly requested.
- The TUI uses pure ASCII borders (`+`, `-`, `|`, `=`) and ANSI color escapes (`\x1b[...m`) over lightweight `std.nogc_sync_mut.tui.terminal` primitives, avoiding UTF-8 truncation issues and keeping the native binary build fast and low-RSS.
- The backing LLM CLI runs in a detached tmux/SMUX session (`cs-smux-<alias>`), keeping session state alive across TUI detach/reattach and supporting `/switch <alias>` safely (preserving the original session if target auth fails, `LLM-04`), `/usage`, `/mode`, `/server <op>`, and `/quit`.
