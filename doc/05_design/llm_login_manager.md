# LLM Login Manager

**Caret Suite (CS) · Final module design and implementation plan · 2026-12-27**

A user should be able to run `cs agy` or `cs slang` on a machine with no CS daemon running. CS starts its local service, resolves the selected profile and opens the right SMUX pane. It asks for human intervention only when an authorization or configuration decision remains.

This document extends the existing CS Server design. Commands beginning with `cs`, data types and tests below are proposed contracts. Provider commands and Slang routes are based on the references in §10. No live login, subscription or GPU was tested for this design.

## 1. When is information alone enough?

**An email and a plan name cannot authorize access.** A valid existing provider session, a provisioned API credential or a trusted local Slang runtime can allow unattended use. A new consumer subscription usually needs the account holder to authorize the CLI. Saving a profile never implies that consent was granted.

| Situation | Information CS needs | Human action | What CS can do next |
|---|---|---|---|
| First run, existing native login | Provider and execution host, both defaultable | Confirm account only if the intended identity is ambiguous | Verify in the same credential context, then attach or launch |
| First subscription login | Provider, optional alias, intended organization if relevant | Select account, approve access, complete any MFA or SSO | Verify, cache nonsecret metadata and open the pane |
| Returning user | Existing profile or default | None while valid and unambiguous | Let the native client refresh normally |
| Expired or revoked grant | Existing profile | Reauthorize only if native renewal fails | Keep the workspace and show recovery instructions |
| Preconfigured API access | Endpoint, credential reference, project if applicable | Provision credential once if missing | Resolve it on the execution host |
| Local Slang | Approved model or configured default | None if installed, authorized and within resource policy | Reuse the runtime or start a managed instance |
| Remote Slang | Approved host, route, model and access method | Establish trust and access once if missing | Connect through the authorized CS worker or gateway |
| Buy, renew or change paid plan | Provider billing portal | Account owner completes billing action | Refresh entitlement evidence afterward |

No CS form asks for Google passwords, MFA secrets, browser cookies, OAuth refresh tokens or subscription payment details. A user-entered plan label is a preference or note. It cannot establish entitlement.

### Three explicit operating modes

| Mode | Example | Allowed effects |
|---|---|---|
| Information only | `cs login inspect agy personal --cached --json` | Read local cached metadata only. No daemon startup, network, browser, provider process or profile mutation. Return unknown on a cache miss. |
| Unattended execution | `cs agy --account personal --non-interactive` | Start the service, verify and reuse existing authorization. Never open a browser, prompt, switch accounts or change billing method. |
| Interactive setup | `cs login add agy personal --open` | Create a profile, request provider authorization if needed and attach on success. |

A fresh inspection with `cs login inspect agy personal --refresh` may start the daemon and contact the provider. Show the observation time and source. Never start an inference request to refresh account metadata.

Example unattended result when the profile exists but needs authorization:

```json
{
  "profile": "agy/personal",
  "host": "local",
  "state": "action_required",
  "missing_information": [],
  "required_action": "authorize_in_browser",
  "continue_with": "cs login authorize agy personal",
  "pane_id": null
}
```

Use exit 0 for a completed operation, 2 for missing configuration, 3 for human authorization, 4 for unavailable service, 5 for identity or isolation conflict, and 6 for unsupported capability. A completed inspection can report unknown fields without failing. Never include a live login URL or code in JSON diagnostics.

## 2. Provider requirements

| Provider | Minimum configuration | First authorization and occasional actions | Evidence to collect |
|---|---|---|---|
| Antigravity CLI (AGY) | Profile, host, Google billing path when ambiguous. Cloud project for applicable enterprise paths | Select Google account and plan or project. Approve access. For manual login, return the code to AGY. | `agy login --status`, `agy usage --json`. Preserve each quota group and reset. Identity and tier may remain unknown. |
| OpenAI Codex | ChatGPT or API mode, profile, optional workspace. Separate CODEX_HOME and verify credential backend | Approve browser or device login. Organization policy may restrict device codes or require workspace selection. | App-server account/read, account/rateLimits/read and update events. Treat CLI login status alone as presence evidence. |
| Claude Code | Subscription or Console mode, profile, organization when relevant. Separate CLAUDE_CONFIG_DIR and verify storage | Use `claude auth login`, complete browser approval and any organization SSO | `claude auth status` JSON. Read supported status-line usage windows with opt-in. Login expiration and quota reset are different fields. |
| Kimi Code | CLI family, region, profile and supported KIMI_CODE_HOME | Use native `/login` and authorize device for Kimi Code. Kimi Platform uses a separately provisioned API key. | Native `/status` and `/usage` where supported. Diagnostics alone cannot verify identity. |
| Gemini CLI | Supported enterprise path or API project, corresponding credential reference | Complete applicable enterprise login or key provisioning | Check installed capabilities and project limits. Route affected consumer users to AGY setup with their agreement. |
| Slang (Simple LLM Server) | Runtime or approved endpoint, model and trust policy | No consumer OAuth. Provision remote access or approve model installation if missing. | Runtime identity, reachability, access, model residency and optional generation proof. Plan and renewal are inapplicable. |

Keep API billing separate from subscriptions. Never silently fall back to a paid API key. Filter inherited provider variables that could override the chosen login mode. Probe installed versions before enabling commands. A slash command belongs in the provider's command UI only. If its availability is uncertain, offer instructions instead of sending it as a model prompt.

## 3. Architecture and local startup

```mermaid
flowchart TD
    UI["CS CLI, TUI and GUI"] --> Boot["Connect or start local CS"]
    Boot --> Host["Selected CS execution host"]
    Host --> Manager["LLM Login Manager"]
    Manager --> Profiles["Profile registry and access policy"]
    Manager --> Cli["Provider CLI adapters"]
    Manager --> Local["Slang runtime adapter"]
    Cli --> Auth["Native login and credential store"]
    Local --> Runtime["Shared runtime or authorized endpoint"]
    Cli --> Mux["SMUX session owner"]
    Local --> Mux
```

Implement the manager as a Simple library within the CS host service. Keep the same contract on local and remote hosts. Reuse the existing orchestrator, provider planner, checked pane launcher, SMUX owner and llm_runtime. The manager has no permanent daemon of its own.

1. Resolve explicit host, profile host, then local default. Refuse an unavailable explicit remote target. Never reroute its workspace or credentials.
2. Connect through a per-user Unix socket or Windows named pipe. Verify peer ownership and protocol compatibility.
3. On absence, acquire a per-user startup lock, recheck and spawn the bundled CS service in the background. Wait for a bounded readiness handshake. Concurrent clients share the result.
4. Verify stale endpoint ownership before cleanup. Surface startup failures with redacted diagnostics. Do not kill an incompatible service with live sessions.
5. Keep detached panes, active login operations and inference leases alive. Proposed idle timeout is five minutes after the last lease. Externally managed Slang servers always retain their own lifecycle.

### Ownership and storage

| Component | Owns |
|---|---|
| Client | Presentation, explicit selection, external browser handoff, private user input |
| Manager | Profile IDs, policy, capability checks, login state, observations and launch tickets |
| Provider CLI or host credential store | Authentication grants and refresh lifecycle |
| Orchestrator | Isolated user or container, credential namespace, resource allocation |
| SMUX | PTY, writer lease, resize, detach and reconnect |
| Slang runtime registry | Endpoint, model, process generation, readiness and shared runtime leases |

Do not create a second account database or pass provider grants through the CS control API. Only profile IDs and sanitized observations cross hosts. Bind every operation to the requesting CS principal and its authorized host.

## 4. AGY reference implementation

### Local interactive path

```bash
cs login add agy personal --open
cs login inspect agy personal --refresh
cs login usage agy personal
cs agy --account personal
```

1. Resolve the AGY executable and supported flags in the target worker. Reserve an exclusive login lease for this credential namespace.
2. Run `agy login --status` in that worker. If a valid matching session exists, skip login. If an unrelated identity is present, stop before touching it.
3. For local interactive login, run `agy login` in a private PTY. The user selects the account and billing path and handles any Google challenges. When the native callback succeeds, no manual code transfer is needed.
4. Verify status again using the same executable, worker, environment and credential context. If identity is absent, label it unverified. Require explicit confirmation for ambiguous personal use and enforce strict identity policy for managed workspaces.
5. Run `agy usage --json` when supported. Failure to retrieve quota does not invalidate a verified login. Record unsupported API-key quota and unavailable enterprise data accurately.
6. Close and discard the private authentication PTY. Start plain `agy` in a fresh interactive SMUX pane in the chosen workspace. Attach immediately for `--open`. Display provider, profile, host, verification state and quota freshness in the pane header.

### SSH, container or headless host

```bash
cs --server xeon-64thread login add agy work --headless --open
```

Run `agy login --no-browser` in the target worker. Present the native authorization URL privately to the initiating client. The user opens it in an external browser, authorizes the intended account and pastes Google's returned code directly into the waiting private PTY. The code belongs to that attempt and must never enter shell history, logs, recordings, agent context, clipboard synchronization or persistent scrollback.

Simple Browser may present the handoff, progress and cancellation UI. Google forbids developer-controlled embedded OAuth user agents. Keep credentials, MFA and consent in a user-controlled external browser. Headless means the execution host needs no display. First-time consent still requires the account holder.

Bind the private PTY to one writer and attempt ID. On timeout, cancellation or disconnect, invalidate the attempt and terminate only its owned login process. Recheck native status before retrying in case consent completed during disconnection. Never automatically replay a code.

### Two accounts at once

AGY may use the host keyring. A different HOME directory alone is insufficient evidence of separation. Start with one existing native account per credential namespace. For concurrent accounts use separately provisioned users or persistent workers with independent keyrings, private storage and no shared host keyring socket. Share read-only binaries and image layers.

```bash
cs login add agy work --isolation worker
cs login use agy work
cs agy --account personal --new
cs agy --account work --new
cs pane switch 3 --account personal
```

Changing the default affects future launches. Pane switching verifies the new profile, launches a replacement, waits for readiness and then changes focus. Keep the original pane if any step fails. Never transfer conversation history, workspace permissions or provider session IDs across identities automatically. Logout is a separate explicit operation scoped to the selected namespace. Refuse it if the scope is shared or unknown.

## 5. Slang access through the same manager

Slang is a first-class provider. The user selects it with the same profile commands and receives a CS chat pane backed by Simple's inference client. A Slang profile identifies an authorized runtime and model. It has no fictitious subscription or browser session.

| Mode | Configuration | Access and execution |
|---|---|---|
| In-process | Approved model artifact and runner policy | Check CS principal, model permission and memory admission. Acquire the shared runtime handle. No HTTP credential. |
| Managed local HTTP | Model root, selected model, loopback binding | Reuse an approved instance or start it once. Restrict access to the intended user through the host service or protected gateway. |
| Existing local service | Registered endpoint and model | Probe and attach. Never stop a service that CS did not start. |
| Remote Slang | Authorized worker or authenticated TLS gateway, route and model | Verify host trust, principal and model permissions. Resolve any credential reference on the execution host. Never expose a development listener to the LAN. |

### Proposed CLI

```bash
cs login add slang local --runtime managed --model Qwen2.5-1.5B-Instruct-GGUF
cs login inspect slang local --refresh
cs slang --account local
cs login add slang spark --server spark --runtime existing --model coder
cs login verify slang spark --generate
cs slang --account spark
```

Here `spark` is an example registered CS host and `coder` is an example model alias. Resolve both from the host registry. If several endpoints match, request an endpoint ID. Never scan the LAN. Accept `--profile` as a synonym for `--account` so local model selection reads naturally.

### Verification sequence

1. **Access** — Resolve the host, endpoint trust and permitted model. A public health response cannot establish authorization. When a gateway protects inference separately, keep inference access unknown until verified.
2. **Liveness** — For HTTP, call `GET /health`. Record timeouts separately from authentication failures. For in-process use the runtime handle's health state.
3. **Catalog** — Call `GET /v1/models`. An empty list means no advertised models. An advertised artifact may still be unloaded.
4. **Residency** — Compare the requested model with a managed launch receipt or verified runtime capability report. Bind evidence to the process generation. Invalidate it on restart or model change.
5. **Inference proof** — Only on explicit `--generate` or a real user request, send a bounded `POST /v1/chat/completions` for the chosen model. Require a valid completion, matching model evidence and a clean finish. Verify streaming and cancellation independently. Never silently substitute another model.
6. **Pane** — Attach a CS chat client in SMUX using the route and model lease. Show host, model, access and readiness. Display context, queue, memory and throughput only when measured. Display subscription as N/A.

| Observation | User-facing result | Recovery |
|---|---|---|
| 401 or 403 | Credential required or permission denied | Resolve the proper reference or request access. Do not retry with unrelated credentials. |
| Healthy server, empty catalog | No model available | Choose an approved installed model or request installation. |
| Catalog match, unknown resident model | Listed, inference unverified | Offer an explicit test. Allow the first user request to verify on demand. |
| Resident model differs | Model mismatch | Select another approved route or request a managed drain and reload. |
| 503 or insufficient memory | Runtime unavailable or busy | Show reason, queue or retry within bounds. Preserve active sessions. |

Share one admitted runtime per compatible host, model, runner and isolation policy. Use single-flight startup and reference-counted leases. Never load a GPU model per pane. No model download, eviction or disruptive reload occurs during inspection.

## 6. Pure Simple implementation contract

The control plane uses Simple process, PTY, async, SDN, JSON, HTTP, IPC and host credential interfaces. Official provider CLIs remain external. No Python, Node or third-party account switcher is required by the manager itself.

| Proposed module under src/app/llm_caret/ | Responsibility |
|---|---|
| client/bootstrap.spl | Local service lock, startup, handshake and recovery |
| login/manager.spl | Single account registry, authorization policy and operation leases |
| login/provider.spl | Typed capability table shared with the existing provider CLI planner |
| login/agy.spl | Native AGY auth, status and quota parsing |
| login/slang.spl | Runtime registry, access checks, residency and model leases |
| login/observations.spl | Evidence, timestamps, expiry, source and redaction |
| login/pane.spl | Checked launch tickets, identity binding and SMUX handoff |
| login/handoff.spl | Private PTY, timeout, cancellation and browser handoff |

Keep shared provider contracts in Simple's common library. Add adapters to existing code where the responsibility already exists. Avoid parallel implementations of host selection, secret resolution and model discovery.

### Typed operations

| Operation | Result | Invariant |
|---|---|---|
| inspect(profile, freshness) | Snapshot | Cached reads perform no external work |
| requirements(profile, intent) | Missing fields and required actions | No side effects |
| authorize(profile, mode) | Ready, pending action or typed error | At most one login per credential namespace |
| observe_usage(profile) | Quota windows, capacity or unavailable | No synthetic model turns |
| acquire(profile, workspace, model) | Short-lived launch ticket | Bound to principal, host, profile revision and verified execution context |
| attach(ticket) | Pane reference | Recheck revision and consume ticket once |
| release(lease) | Released or already released | Idempotent, no implicit logout |
| logout(profile) | Confirmed or blocked | Only native provider logout in a proven scope |

A profile stores a stable ID, alias, provider, execution host, authentication mode, isolation policy, optional credential reference, workspace policy and default model. Represent authentication, identity, entitlement, usage, runtime readiness and pane state independently. Mark each field as observed, user-declared, unknown, stale or inapplicable. Store timestamps in UTC and render locally.

Illustrative SDN with no secret values:

```sdn
profiles:
    personal:
        provider: agy
        host: local
        auth: native
        isolation: worker
    spark:
        provider: slang
        host: spark
        runtime: existing
        endpoint_ref: local_slang
        model: coder
        auth: host_policy
```

## 7. Dashboard and switching

Show **Profiles**, **Sessions** and **Required actions** as separate views. A selected row expands to show provider evidence, account or model, host, last verified time, outstanding action and available operations. The example below uses fictional states.

| Profile | Access | Plan or runtime | Usage | Next action |
|---|---|---|---|---|
| agy/personal | Verified | Unknown tier | Group A 62% remaining | Open |
| agy/work | Pending | Unknown | Unknown | Complete browser consent |
| codex/team | Verified | Reported workspace | Stale | Refresh |
| slang/spark | Host authorized | coder listed | Capacity unknown | Open or test model |

Keep quota groups, units, used versus remaining, window duration and absolute reset times distinct. Do not infer a paid tier from model availability. Prefer provider events. Proposed polling defaults are five minutes for active accounts, manual refresh for dormant profiles and exponential backoff after throttling. Show reset times in the user's timezone. Warn before account changes. Never rotate identities automatically to bypass limits.

### Lessons from existing switchers

[agy-auth](https://github.com/fikrilal/agy-auth) and [agy-switch](https://github.com/anglee0323/agy-switch) demonstrate account aliases, quota displays and active account switching. [Antigravity CLI Multi-Account](https://github.com/XiaoXioe/antigravity-cli-multi-account) describes replacing a Linux keyring entry. [CC Switch](https://github.com/farion1231/cc-switch) also manages provider configurations and proxy routes. Their behavior is implementation evidence, not a supported vendor API. CS adopts their selection and visibility features while binding each pane to an isolated execution context. Avoid copying native tokens, rewriting global credentials and proxying subscription grants between vendors.

## 8. Delivery and acceptance gates

| Phase | Deliverable | Required proof |
|---|---|---|
| P0.1 | Local bootstrap, registry and inspection | Concurrent cold starts produce one daemon. Cached inspection starts zero processes and performs zero network calls. |
| P0.2 | AGY login to visible SMUX pane | Real local and SSH flows, valid-session reuse, cancellation, expiry and private-code handling. |
| P0.3 | Slang local and remote access | Real model output, authorized remote route, denied route, mismatched model, restart and two panes sharing one runtime. |
| P0.4 | Multi-account isolation | Two distinct AGY identities run concurrently. Recheck both after refresh, switch, restart and logout of one account. |
| P1 | Codex, Claude, Kimi and Gemini compatibility | Versioned fixtures and native smoke tests per supported host. Disable unsupported operations explicitly. |
| P2 | Unified dashboard and recovery | Reattach, stale observations, provider changes, resource measurements and GUI/TUI parity. |

### Release tests

- **LLM-01** — With missing authorization, unattended launch returns action_required and creates no interactive pane. With an existing grant, a fresh launch asks no questions.
- **LLM-02** — A wrong organization, inherited API key or shared keyring blocks ambiguous launch. No billing fallback.
- **LLM-03** — Login codes and URLs are absent from logs, crash reports, session recordings and agent-readable history. A second client cannot read or write the private PTY.
- **LLM-04** — Switch failure preserves the original pane and writer. Reattach restores the existing process. Provider resume is a separate operation.
- **LLM-05** — Missing quota fields, unlimited or unknown values and malformed JSON never become zero remaining. An unsupported CLI version cannot trigger prompt injection through slash-command fallback.
- **LLM-06** — A healthy Slang endpoint with no usable model cannot report inference verified. A model reload invalidates prior proof.
- **LLM-07** — Remote host loss never redirects a request locally. Releasing the last pane leaves external services untouched.
- **LLM-08** — A real Slang stream delivers incremental content before completion. Cancelling it releases the request while another session continues.
- **LLM-09** — Test Linux desktop and SSH first, then Windows and macOS separately. Record CLI version, host credential backend, isolation method and evidence for each. Fixture passes do not certify live OAuth.

Proposed performance gates on a documented reference host with 20 profiles and 10 endpoints are p95 cached listing below 100 ms and event-to-UI updates below 500 ms. Measure daemon startup, warm pane attachment, idle RSS, GPU residency and first-token latency separately. Require zero provider processes for dormant profiles and zero paid background prompts.

## 9. Definition of done

On a clean CS installation with an available AGY binary and a configured Slang model, a user can authorize AGY once, open its authenticated pane, detach, restart CS and reconnect without reentering credentials while the grant remains valid. The same user can open a Slang pane without a cloud login, verify the selected model, and use a second pane without duplicating the model. An administrator can inspect cached requirements without causing an external action. Every unsupported or ambiguous operation has a specific recovery path.

## 10. References and verification scope

- Internal baseline — CS Server design and implementation plan, 2026-12-26. Reuse its account, host, provider and runtime boundaries.
- [Caret multi-subscription architecture](https://github.com/ormastes/simple-caret-suite/blob/d2469b8e136eaa99c4d479777448435cc56679f4/doc/04_architecture/caret_multi_subscription_login_agent.md) and [checked pane planner](https://github.com/ormastes/simple-caret-suite/blob/d2469b8e136eaa99c4d479777448435cc56679f4/src/app/llm_caret/agent_plan.spl).
- [Slang HTTP dispatcher](https://github.com/ormastes/simple/blob/release/1.0.0/src/lib/gc_async_mut/slang/entrypoints/openai/api_server.spl) reviewed for route definitions. [Slang setup guide](https://github.com/ormastes/simple/blob/d379f4370fb8033a25e177edfa7e96e99be98e3c/doc/07_guide/app/llm/local_llm_slang_caret_setup.md) and [real-model system test](https://github.com/ormastes/simple-caret-suite/blob/d2469b8e136eaa99c4d479777448435cc56679f4/test/03_system/app/llm_caret/caret_slang_local_hello_system_spec.spl).
- [AGY authentication](https://antigravity.google/docs/install/?tab=cli), [quota reporting](https://antigravity.google/docs/cli/commands/usage/), [conversation resume](https://antigravity.google/docs/cli/commands/resume/) and [Google OAuth policies](https://developers.google.com/identity/protocols/oauth2/policies).
- [Codex app-server](https://developers.openai.com/codex/app-server/), [Claude Code CLI](https://code.claude.com/docs/en/cli-reference), [Kimi Code commands](https://moonshotai.github.io/kimi-code/en/reference/slash-commands.html) and [Gemini CLI transition](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/).

## 11. Three Execution & Server Modes

Caret Suite supports three explicit launch modes across `cs` and `cs-login`:

| Mode | Name | Enabled When | Daemon Lifecycle | Pipeline |
|---|---|---|---|---|
| **1 (Default)** | `direct_local` | No server flags or env vars (or `--direct` / `--launch-mode=direct`) | Zero daemon probes, zero daemon spawns. | Opens local LLM CLI directly inside the CS TUI (or `--hello`), using native local login state if signed in or native unauthenticated CLI otherwise. |
| **2** | `specified_server` | `--server <addr>`, `--use-cs-server`, `--use-scv-server`, `--launch-mode=specified`, or env `CS_SERVER_ENABLED=1` / `SCV_SERVER_ENABLED=1` / `CS_SERVER_URL` / `SCV_SERVER_URL` | Connects only to the specified daemon `cs_server`. Fails closed (`exit 4`) if unreachable; never falls back to Mode 1 or spawns a hidden local daemon. | Server-Managed Pipeline: resolves profile, verifies credential namespace, acquires launch ticket (`exit 3` if `action_required`), launches inside CS TUI. |
| **3** | `local_temp_daemon` | `--local-temp-server`, `--local-scv-temp-server`, `--cs-server-auto`, `--launch-mode=local-temp`, or env `CS_LOCAL_TEMP_SERVER=1` / `SCV_LOCAL_TEMP_SERVER=1` | Single-flight auto-starts a hidden local temporary `simple-cs-server` (loopback-only, `0700` temp state dir, `flock`, `9>&-`, 5-min idle timeout). | Exact same Server-Managed Pipeline as Mode 2 against `http://127.0.0.1:<port>`, reporting `temp_daemon_pid`. |

### Conflict Guards
- Unknown `--launch-mode` -> exit `2` (`invalid_launch_mode`).
- `--direct` + any server/temp-server flag or env -> exit `2` (`conflicting_direct_and_server_flags`).
- Explicit specified server (`--server` / `CS_SERVER_URL` / `SCV_SERVER_URL`) + local temp server flag or env -> exit `5` (`conflicting_specified_and_local_temp_server`).

### Interactive CS TUI, Desktop GUI & Future Mobile GUI Surfaces
Interactive panes launched with `--tmux-target <S:W>` MUST use the canonical **`cs`** binary (`src/app/llm_caret/cs_main.spl`, 2-column split TUI in `src/app/llm_caret/cs_dashboard.spl`), never a parallel TUI shim (the temporary `src/app/llm_caret/login/tui.spl` shim was removed during MDSOC+ deduplication). If no native `cs` binary is installed yet, `cs-login agy --tmux-target` fails closed (`exit 4`, `cs_tui_binary_not_installed`) unless `--raw-cli` is explicitly passed for a bare provider CLI.

Desktop GUI (`cs_gui.spl`, `cs_gui_native_host.spl`, A2UI) and the future Mobile GUI (responsive iOS/Android touch client over A2UI + authenticated TLS `simple-cs-server`, Mode 2 only) share the same `30.app_core` contract. See:
- [`doc/04_architecture/caret_suite_mdsoc_plus_architecture.md`](../04_architecture/caret_suite_mdsoc_plus_architecture.md)
- [`doc/05_design/caret_suite_surfaces_tui_gui_mobile.md`](caret_suite_surfaces_tui_gui_mobile.md)

### Additional Release Gates
- **LLM-10** — Default Mode 1 (`direct_local`) starts zero daemons, makes zero daemon probes, and opens local CLI whether locally signed in or not. Explicit `--account` with `--non-interactive` preserves `LLM-01`.
- **LLM-11** — Mode 2 (`specified_server`, CS/SCV enabled) connects only to the specified daemon, fails closed (`exit 4`) when unreachable with zero fallback/spawn, and rejects conflicting flags (`exit 2` / `exit 5`).
- **LLM-12** — Mode 3 (`local_temp_daemon`, local CS/SCV temp server enabled) single-flight starts a hidden loopback temp `simple-cs-server` and executes the exact same Server-Managed Pipeline as Mode 2.
