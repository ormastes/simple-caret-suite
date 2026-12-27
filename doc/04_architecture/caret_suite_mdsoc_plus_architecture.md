# Architecture: Caret Suite MDSOC+ Architecture & Multi-Surface Topology

- **Status:** Canonical (Phase 1 landed 2026-12-27)
- **Repository:** [`ormastes/simple-caret-suite`](https://github.com/ormastes/simple-caret-suite)
- **Capsule Manifest:** [`src/app/llm_caret/capsule.sdn`](../../src/app/llm_caret/capsule.sdn)
- **Surface Design:** [`doc/05_design/caret_suite_surfaces_tui_gui_mobile.md`](../05_design/caret_suite_surfaces_tui_gui_mobile.md)
- **Docs Index:** [`doc/README.md`](../README.md)

---

## 1. Repository & Product Relation

`ormastes/simple-caret-suite` is the single canonical Caret Suite monorepo. **`caret` lives inside `simple-caret-suite`** alongside the multi-agent **`cs` / `caret_suite`** workbench and the headless suite services:

| Suite Member | Package Manifest | Source Root | Entrypoint(s) | Role |
|---|---|---|---|---|
| **`simple-caret`** (`caret` + `cs` / `caret_suite`) | `packages/simple-caret/package.sdn` | `src/app/llm_caret/` | `cs_main.spl` (`bin/cs`, `bin/caret_suite`), `main.spl` (`bin/caret`), `cs_login_cli_main.spl` (`cs-login` interim helper) | Single-agent CLI/chat/messaging (`caret`) and multi-agent TUI / Desktop GUI / future Mobile GUI workbench (`cs`). |
| **`simple-cs-server`** | `packages/simple-cs-server/package.sdn` | `src/app/cs_server/` | `main.spl` | Headless HTTP/TLS control & inference gateway (ACL, principal digests, approval inbox, `/v1/*`). Zero GUI/TUI/GPU deps. |
| **`simple-scv`** | `packages/simple-scv/package.sdn` | `src/app/scv/` | `main.spl` | Source Control Verification gateway (read/publish lanes, topic admission). |
| **`simple-orchestrator`** | `packages/simple-orchestrator/package.sdn` | `src/app/orchestrator/` | `main.spl` | Multi-host, container (OCI/Podman), and remote pane orchestration. |
| **`simple-devhub`** | `packages/simple-devhub/package.sdn` | `src/app/devhub/` | `main.spl` | Developer hub (storage, wiki, mail, issue evidence adapters). |
| **`simple-dev-server`** | `packages/simple-dev-server/package.sdn` | `src/app/dev_server/` | `main.spl` | Developer services and archive hosting. |

**Boundary with `ormastes/simple`:**
- `ormastes/simple` owns the compiler, runtime, and shared SDK contracts (`std.common.contracts.provider_cli.*`, `std.common.app_interface.*`, `std.common.ui.a2ui.*`).
- `ormastes/simple/src/app/llm_caret/`, `scv/`, `orchestrator/`, `devhub/`, and `dev_server/` are **Phase 1 frozen compatibility copies** per `repository_ownership.md` and `config/check/frozen_migrated_sources.sdn`. All ongoing Caret / CS / Caret Suite edits happen in `ormastes/simple-caret-suite`.

---

## 2. Current-State Map & Violations Audit

### Verified Duplications & Architectural Violations (as of `7ea3104`)

| Area | Existing Canonical Module(s) | Parallel / Duplicate Module | Status / Action |
|---|---|---|---|
| **Interactive TUI** | `src/app/llm_caret/cs_main.spl` + `cs_dashboard.spl` + `pane_backend.spl` | `src/app/llm_caret/login/tui.spl` | **FIXED (Phase 1):** `login/tui.spl` deleted; `login/cli.spl` resolves real `cs` binary or fails closed (`exit 4`). |
| **`bin/cs` launcher** | `ormastes/simple/bin/cs` | Missing in `simple-caret-suite/bin/` | **FIXED (Phase 1):** `bin/cs` and `bin/cs.cmd` added to `simple-caret-suite/bin/`. |
| **Provider enum** | SDK `std.common.contracts.provider_cli.subscription_profile_v1` (`ProviderCliProviderV1`) | `src/app/llm_caret/login/provider.spl` (`LoginProviderKindV1`) | **BRIDGED (Phase 1):** `login_provider_to_sdk_name_v1`, `login_provider_from_sdk_name_v1`, `login_provider_is_sdk_contract_v1`. Full merge in Phase 2. |
| **Profile / subscription store** | `src/app/llm_caret/auth/subscription_store_v1.spl` (`CaretSubscriptionStoreV1`) | `src/app/llm_caret/login/manager.spl` (`LlmLoginManagerV1`) | **BRIDGED (Phase 1):** `login_profile_to_subscription_fields_v1`, `login_profile_matches_subscription_v1`. Full merge in Phase 2. |
| **Usage / quota model** | `src/app/llm_caret/auth/account_usage_v1.spl` (`CaretAccountUsageStoreV1`) | `src/app/llm_caret/login/observations.spl` (`UsageObservationV1`) | **BRIDGED (Phase 1):** `usage_observation_allowance_summary_v1`. Full merge in Phase 2. |
| **Login handoff state** | `src/app/llm_caret/auth/login_agent_v1.spl` (`CaretLoginAgentV1`) | `src/app/llm_caret/login/handoff.spl` (`LoginHandoffManagerV1`) | **DOCUMENTED:** Phase 2 unifies state machine transitions while preserving single-writer private PTY & redaction invariants. |
| **AGY CLI adapter** | `src/app/llm_caret/agy_cli.spl` | `src/app/llm_caret/login/agy.spl` + `_run_agy_*` in `login/cli.spl` | **DOCUMENTED:** Phase 2 delegates status/usage argv execution through `agy_cli.spl`. |
| **Checked pane launch** | `src/app/llm_caret/agent_plan.spl` + `pane_backend.spl` | `src/app/llm_caret/login/pane.spl` | **DOCUMENTED:** Phase 2 folds launch-ticket checks into `agent_plan.spl`. |
| **CLI entrypoint** | `src/app/llm_caret/cs_main.spl` (`cs`) | `src/app/llm_caret/cs_login_cli_main.spl` (`cs-login`) | **INTERIM:** Kept compact while `cs_main.spl` finishes fresh-SDK linking (`rt_stdin_read_timeout_v1`); folds into `cs login` subcommand in Phase 2. |
| **Pure reducer vs TUI painter** | `src/app/llm_caret/cs_dashboard.spl` | Mixes reducer, process launch, and ANSI frame painting in 2,185 lines | **Phase 2 target:** Split headless state reducer (`30.app_core`) from TUI painter (`40.surfaces.tui`). |
| **GUI host coupling** | `src/app/llm_caret/cs_main.spl` | Statically imports `cs_gui_native_host.spl` (`src/os` / Engine2D) | **Phase 2 target:** Optional/pluggable GUI surface adapter so headless/TUI builds stay compact. |

---

## 3. To-Be MDSOC+ Architecture (Layers + Vertical Concern Dimensions)

MDSOC+ composes **6 horizontal layers** (strictly downward dependencies) with **5 vertical concern dimensions** declared in [`src/app/llm_caret/capsule.sdn`](../../src/app/llm_caret/capsule.sdn):

```mermaid
flowchart TB
    subgraph E["50.entrypoints"]
        CS["cs / caret_suite (cs_main.spl)"]
        CARET["caret (main.spl)"]
        CSSRV["simple-cs-server (cs_server/main.spl)"]
        CSL["cs-login (interim subcommand helper)"]
    end

    subgraph S["40.surfaces (Swappable UI Clients)"]
        TUI["TUI (cs_dashboard.spl, workbench/tui_*)"]
        GUI["Desktop GUI (cs_gui.spl, cs_gui_native_host.spl, cs_launch_modal.spl)"]
        MOB["Mobile GUI — Future (iOS/Android touch, A2UI + TLS cs_server)"]
    end

    subgraph C["30.app_core (Headless Core & Authority)"]
        A2UI["a2ui/ (cs_app_interface, cs_commands, cs_queries, cs_live_host, cs_session_store)"]
        WF["cs_profile_workflow_v1, auth_a2ui_surface_v1, cs_monitor_v1"]
    end

    subgraph A["20.adapters (External I/O)"]
        CLIS["agy_cli, codex_cli, claude_cli, openai_compat"]
        NET["cs_client_v1, loopback_http_v1, browser_bridge_v1, ssh_callback_tunnel_v1"]
        EXEC["pane_backend (smux/tmux), cs_orchestrator_v1"]
    end

    subgraph D["10.domain (Pure State & Policy)"]
        AUTH["auth/ (subscription_store_v1, login_agent_v1, account_usage_v1, security_service_v1)"]
        LOGIN["login/ (manager, agy, slang, handoff, pane)"]
        CONT["agent_plan, cs_container_lifecycle_v1, cs_container_image_gc_v1, model_catalog_v1"]
    end

    subgraph K["00.contracts (Zero I/O, Zero Secrets)"]
        SDK["SDK: std.common.contracts.provider_cli, app_interface, ui.a2ui"]
        LOCAL["cs_dashboard_model, client/bootstrap, login/observations, login/provider, cs_client_hardening_v1"]
    end

    E --> S
    E --> C
    S --> C
    C --> A
    C --> D
    A --> D
    A --> K
    D --> K
    CSSRV --> D
    CSSRV --> A
    CSSRV --> K
```

### Vertical Concern Dimensions (Orthogonal to Layers)

| ID | Dimension | Scope Across Layers |
|---|---|---|
| **D1** | `identity_auth` | Secret-free profiles, OAuth handoff, keyring isolation, logout guards, URL/code redaction |
| **D2** | `execution_server_mode` | Mode 1 `direct_local` (default), Mode 2 `specified_server` (CS/SCV), Mode 3 `local_temp_daemon` |
| **D3** | `workspace_container_orch` | Worktrees, OCI/Podman containers, image GC, remote worker orchestration, `smux` panes |
| **D4** | `observability_quotas_trace` | Quota buckets/windows, process/screen telemetry, SPipe traceability, observation freshness |
| **D5** | `multi_surface_ui` | TUI (2-column split), Desktop GUI (Engine2D/Skia + HTML/A2UI), Future Mobile GUI (touch/responsive) |

---

## 4. Tree-Level Encapsulation & Extracted Common Tree Nodes

| Relative Common Node Path | Owner Layer | Purpose |
|---|---|---|
| `std.common.contracts.provider_cli` *(SDK)* | `00.contracts` | Single source of truth for `ProviderCliProviderV1`, `SubscriptionProfileV1`, `LoginEnvPlanV1`, `LoginChallengeV1`. |
| `std.common.app_interface` + `std.common.ui.a2ui` *(SDK)* | `00.contracts` | Declarative screen tables, QueryIR, authority policy regions, `sendDataModel: false` contract. |
| `src/app/llm_caret/cs_dashboard_model.spl` | `00.contracts` | Shared `CsAgent` and `CsDashboard` state snapshots consumed by TUI, GUI, A2UI, and monitor. |
| `src/app/llm_caret/client/bootstrap.spl` | `00.contracts` | Single-flight local bootstrap policy + 3-mode resolver (`CsServerLaunchModeV1`, `cs_server_mode_resolve_v1`). |
| `src/app/llm_caret/login/observations.spl` | `00.contracts` | Provenance-tagged observations (`Observed`, `UserDeclared`, `Unknown`, `Stale`, `Inapplicable`), quota buckets, and redaction. |
| `src/app/llm_caret/login/provider.spl` | `00.contracts` | Capability table, override-env filter, slash-command guard, and SDK provider bridge. |
| `src/app/llm_caret/cs_client_hardening_v1.spl` | `00.contracts` | Constant-time compare, CRLF/CTL validators, loopback guard, JSON escaper, CLI exe/env validators. |

Sibling rule: `40.surfaces.tui`, `40.surfaces.desktop_gui`, and `40.surfaces.mobile_gui_future` **MUST NOT** import each other's internal implementation modules or access `20.adapters` / credentials directly. `10.domain`, `20.adapters`, `00.contracts`, and `src/app/cs_server/` **MUST NOT** import `cs_main`, `cs_dashboard`, or `cs_gui*`.

---

## 5. Public-to-Next-Layer Facades & Visibility Matrix

**Public surface per layer:**
- `00.contracts` -> exports pure DTOs, enums, validators, and encoders (zero I/O).
- `10.domain` -> exports stores, policy checks, state machines, and launch ticket planners.
- `20.adapters` -> exports safe process, browser, SSH tunnel, HTTP, pane, and orchestrator drivers.
- `30.app_core` -> exports `CaretA2uiHost`, `caret_screen_sdn_v1`, `caret_authority_regions_sdn_v1`, QueryIR handlers, and `cs_profile_workflow_v1` actions.
- `40.surfaces` -> exports pure frame renderers + interactive event loops (`cs_frame_rows`, `cs_render_gui_frame`, future mobile A2UI client).
- `50.entrypoints` -> thin CLI/daemon argument parsing and startup wiring only.

**Layer × Common Tree Node Visibility Matrix** *(every cell lists: parent-node visibility / next-layer-sibling visibility)*:

| Raw Layer | `provider_cli` (SDK) | `app_interface` / `a2ui` (SDK) | `cs_dashboard_model` | `client/bootstrap` | `login/observations` | `login/provider` | `cs_client_hardening_v1` |
|---|---|---|---|---|---|---|---|
| `00.contracts` | public to parent / public to `10.domain` | public to parent / public to `30.app_core` | public to parent / public to `30.app_core` | public to parent / public to `10.domain`, `50.entrypoints` | public to parent / public to `10.domain` | public to parent / public to `10.domain` | public to parent / public to `20.adapters`, `50.entrypoints` |
| `10.domain` | consume-only / facade via `auth/` & `login/` | — | — | consume-only / facade via `login/manager` | consume-only / re-export snapshot summary | consume-only / facade via `login/manager` | consume-only / internal validation |
| `20.adapters` | consume-only / `LoginEnvPlanV1` | — | — | — | consume-only / redact diagnostics | consume-only / env override filtering | consume-only / HTTP, CLI & env guards |
| `30.app_core` | consume-only / `a2ui` auth views | consume-only / public to `40.surfaces` | consume-only / public to `40.surfaces` | — | consume-only / public sanitized view | consume-only / capability rows | consume-only / query/route validation |
| `40.surfaces` | — | consume-only / render & events | consume-only / read-only view | — | consume-only / display provenance | — | — |
| `50.entrypoints` | consume-only / CLI decode | consume-only / `--a2ui*` export | consume-only / session init | consume-only / Mode 1/2/3 dispatch | consume-only / JSON CLI output | consume-only / CLI capabilities | consume-only / `--ctl`/`--screen`/`--monitor` |

---

## 6. Multi-Surface Strategy (TUI + Desktop GUI + Future Mobile GUI)

All three user surfaces share **`30.app_core`** (`a2ui/cs_app_interface.spl`, `cs_commands.spl`, `cs_queries.spl`, `auth_a2ui_surface_v1.spl`) and **`simple-cs-server`**:
1. **TUI (`40.surfaces.tui`):** Real 2-column split dashboard (`cs_dashboard.spl`) over `pane_backend` (`smux`/`tmux`). Supports Modes 1, 2, and 3.
2. **Desktop GUI (`40.surfaces.desktop_gui`):** Native Engine2D/Skia window (`cs_gui_native_host.spl`) + HTML/A2UI view (`cs_gui.spl`, `cs_launch_modal.spl`). Supports Modes 1, 2, and 3.
3. **Mobile GUI — Future (`40.surfaces.mobile_gui_future`):** Responsive iOS/Android touch client driven exclusively by A2UI over authenticated TLS `simple-cs-server` (**Mode 2 `specified_server` only** — no local PTY/tmux on phones), OS external browser OAuth (`ASWebAuthenticationSession` / Android Custom Tabs), and `/cs/v1/approvals` inbox. Full wireframes and breakpoints live in [`doc/05_design/caret_suite_surfaces_tui_gui_mobile.md`](../05_design/caret_suite_surfaces_tui_gui_mobile.md).

---

## 7. Three-Phase Migration Sequence

1. **Phase 1 (Landed in this PR):**
   - Delete duplicate `src/app/llm_caret/login/tui.spl`; route `login/cli.spl --tmux-target` to real `cs` binary (fail closed with `exit 4` when uninstalled; `--raw-cli` for explicit bare CLI).
   - Add canonical `bin/cs` and `bin/cs.cmd` launchers and `src/app/llm_caret/capsule.sdn`.
   - Add canonical bridges linking `login/provider.spl`, `login/manager.spl`, and `login/observations.spl` to SDK `ProviderCliProviderV1`, `auth/subscription_store_v1.spl`, and `auth/account_usage_v1.spl`.
   - Publish unified architecture, multi-surface design, and master `doc/README.md` index.
2. **Phase 2 (Next — after fresh SDK ships `rt_stdin_read_timeout_v1`):**
   - Build & install native `cs` / `caret_suite` binary from `src/app/llm_caret/cs_main.spl` and fold `cs_login_cli_main.spl` into `cs login`.
   - Merge `login/*` into `auth/*` + `agy_cli.spl` + `agent_plan.spl` directly (removing bridge structs).
   - Split `cs_dashboard.spl` into headless reducer (`30.app_core`) and pure TUI painter (`40.surfaces.tui`); make `cs_gui_native_host.spl` a pluggable host adapter.
3. **Phase 3 (Mobile & Full Numbered Layout):**
   - Align directory layout with `capsule.sdn` layer boundaries and enforce forbidden imports in CI.
   - Ship the responsive Mobile GUI client over A2UI + TLS `simple-cs-server` (Mode 2 only).
