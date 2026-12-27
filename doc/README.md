# Simple Caret Suite Documentation Index

Canonical monorepo: [`ormastes/simple-caret-suite`](https://github.com/ormastes/simple-caret-suite)  
Parent language/SDK repo: [`ormastes/simple`](https://github.com/ormastes/simple) (holds compiler, SDK contracts, and frozen Phase 1 compatibility copies).

## Terminology & Product Map

| Name | Launcher / Binary | Source Root | Purpose |
|---|---|---|---|
| **Caret Suite** | Repo & suite (`package.sdn`) | `src/app/*` | Monorepo containing Caret, CS Server, SCV, Orchestrator, DevHub, and Dev Server. |
| **`cs` / `caret_suite`** | `bin/cs`, `bin/caret_suite` | `src/app/llm_caret/cs_main.spl` | Multi-agent workbench (**TUI**, **Desktop GUI**, **future Mobile GUI**). |
| **`caret`** | `bin/caret` | `src/app/llm_caret/main.spl` | Single-agent CLI, chat, server, hooks, messaging, and MCP/plugin tooling. |
| **`cs-login`** *(interim)* | `~/.local/bin/cs-login` | `src/app/llm_caret/cs_login_cli_main.spl` | Headless login/mode/server helper (folds into `cs login` in Phase 2). |
| **`simple-cs-server`** | `bin/simple-cs-server` | `src/app/cs_server/main.spl` | Headless HTTP/TLS control & inference gateway (ACL, approval inbox, `/v1/*`). |
| **`simple-scv`** | `scv` / `scv-gateway` | `src/app/scv/` | Source Control Verification gateway. |
| **`simple-orchestrator`** | `simple-orchestrator` | `src/app/orchestrator/` | Multi-host, container (OCI/Podman), and remote pane orchestration. |
| **`simple-devhub`** | `bin/devhub` | `src/app/devhub/` | Developer hub (storage, wiki, mail, issue evidence adapters). |
| **`simple-dev-server`** | `bin/simple-dev-server` | `src/app/dev_server/` | Developer services and archive hosting. |

## Core Architecture & Design Docs

| Category | Document | Scope |
|---|---|---|
| **Architecture (Master)** | [`04_architecture/caret_suite_mdsoc_plus_architecture.md`](04_architecture/caret_suite_mdsoc_plus_architecture.md) | MDSOC+ 6-layer + 5-dimension architecture, visibility matrix, duplication audit, and migration sequence. |
| **Capsule Manifest** | [`../src/app/llm_caret/capsule.sdn`](../src/app/llm_caret/capsule.sdn) | Machine-readable MDSOC+ layers, concern dimensions, and forbidden-import rules. |
| **Architecture** | [`04_architecture/caret_multi_subscription_login_agent.md`](04_architecture/caret_multi_subscription_login_agent.md) | Multi-subscription login handoff architecture (pointer to MDSOC+ master). |
| **Architecture** | [`04_architecture/cs_server_repo_boundary.md`](04_architecture/cs_server_repo_boundary.md) | Headless `simple-cs-server` security & future split boundary ADR. |
| **Design (Surfaces)** | [`05_design/caret_suite_surfaces_tui_gui_mobile.md`](05_design/caret_suite_surfaces_tui_gui_mobile.md) | Multi-surface UI design for **TUI**, **Desktop GUI**, and **future Mobile GUI**. |
| **Design (Login & 3 Modes)** | [`05_design/llm_login_manager.md`](05_design/llm_login_manager.md) | LLM Login Manager (§§1–10) + Three Execution & Server Modes (§11). |
| **Design (Workbench)** | [`05_design/app/llm_caret/caret_workbench_ui_tldr.md`](05_design/app/llm_caret/caret_workbench_ui_tldr.md) | Caret Workbench UI TLDR (`smux`, identity-first, traceability, `Ctrl+G`). |
| **Research** | [`01_research/local/cs_client_agy_login_and_headless_browser.md`](01_research/local/cs_client_agy_login_and_headless_browser.md) | Live `agy` CLI & 6-provider login/action research. |
| **Research** | [`01_research/local/cs_three_mode_server_launch.md`](01_research/local/cs_three_mode_server_launch.md) | Mode 1 (`direct_local`), Mode 2 (`specified_server`), Mode 3 (`local_temp_daemon`) contract. |
| **Test Plan** | [`03_plan/sys_test/llm_login_manager.md`](03_plan/sys_test/llm_login_manager.md) | Gate traceability matrix (`P0.1`–`P0.4`, `P1`, `LLM-01`..`LLM-12`). |

## Directory Structure

- `01_research/` — Local and domain research notes.
- `02_requirements/` — Feature and NFR requirements.
- `03_plan/` — Test plans, agent task breakdowns, and migration plans.
- `04_architecture/` — System and MDSOC+ architecture docs and ADRs.
- `05_design/` — Detailed module, protocol, TUI, GUI, and Mobile surface designs.
- `07_guide/` — User and operator guides.
- `08_tracking/` — Local SDN bug, todo, and feature databases.
- `09_report/` — Verification and completion reports.
