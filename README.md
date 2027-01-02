<p align="center"><img src="https://raw.githubusercontent.com/ormastes/simple/release/1.0.0/assets/brand/simple-iceman.svg" width="72" alt="Simple"></p>

# Simple Caret Suite

Multi-agent terminal/GUI workbench and developer tooling written in [Simple](https://github.com/ormastes/simple): **`caret`** (single-agent CLI/chat/messaging), **`cs` / `caret_suite`** (multi-agent TUI, Desktop GUI & future Mobile GUI), **`simple-cs-server`**, **`simple-scv`**, **`simple-orchestrator`**, **`simple-devhub`**, and **`simple-dev-server`**.

[Remote shell, command execution and X11 viewing for hosted Linux](tools/remote/README.md) ship as source in this package.

Part of the [Simple](https://github.com/ormastes/simple) ecosystem ([Simple language](https://github.com/ormastes/simple), [simply](https://github.com/ormastes/simply)). See [`doc/README.md`](doc/README.md) and [`doc/04_architecture/caret_suite_mdsoc_plus_architecture.md`](doc/04_architecture/caret_suite_mdsoc_plus_architecture.md) for the canonical MDSOC+ architecture and component relation map.

## Components

| Component | Path | Entry point |
|---|---|---|
| `simple-caret` (`cs` / `caret_suite` multi-agent TUI/GUI/mobile-ready workbench + `caret` CLI, messaging, hooks, MCP, plugins) | `src/app/llm_caret/` | `cs_main.spl` (`bin/cs`, `bin/caret_suite`), `main.spl` (`bin/caret`) |
| `simple-cs-server` — headless HTTP/TLS control & inference gateway (ACL, approval inbox, `/v1/*`) | `src/app/cs_server/` | `main.spl` |
| SCV gateway - source control verification gateway | `src/app/scv/` | `main.spl` |
| Orchestrator - multi-host / container / remote pane execution | `src/app/orchestrator/` | `main.spl` |
| Orchestrator fleet - network boot, seat images, reset and power ([guide](doc/07_guide/app/orchestrator_fleet.md)) | `src/app/orchestrator/fleet/` | `main.spl` |
| DevHub - developer hub, integration test framework, storage/wiki/mail adapters | `src/app/devhub/` | `main.spl` |
| Dev Server - developer services and archive hosting | `src/app/dev_server/` | `main.spl` |

## Launch Modes & UI Surfaces (`cs`)

- **Mode 1 (`direct_local`, default):** Opens local LLM CLI directly with zero daemon probes or spawns.
- **Mode 2 (`specified_server`):** Enabled via `--server`, `--use-cs-server`, `--use-scv-server`, or `CS_SERVER_*` / `SCV_SERVER_*` env; connects only to the specified daemon and fails closed (`exit 4`) if unreachable.
- **Mode 3 (`local_temp_daemon`):** Enabled via `--local-temp-server`, `--local-scv-temp-server`, `--cs-server-auto`, or `*_LOCAL_TEMP_SERVER=1`; single-flight starts a hidden loopback temporary `simple-cs-server` running the exact same pipeline as Mode 2.
- **Surfaces:** 2-column **TUI** (`cs_dashboard.spl`), **Desktop GUI** (`cs_gui.spl`, `cs_gui_native_host.spl`, A2UI), and **future Mobile GUI** (responsive iOS/Android over A2UI + TLS `simple-cs-server`, Mode 2 only). See [`doc/05_design/caret_suite_surfaces_tui_gui_mobile.md`](doc/05_design/caret_suite_surfaces_tui_gui_mobile.md).

Each component has its own manifest under `packages/`; the suite manifest is `package.sdn`.
Core compiler SCV code stays in [ormastes/simple](https://github.com/ormastes/simple).

## Status

Early (v0.1.0). Requires a Simple toolchain (`simple`).

## Quick start

Launcher scripts live in `bin/` (`cs`, `caret`, `caret_suite`, `devhub`, `smux`; `.cmd` variants for Windows):

```bash
bin/cs
bin/caret_suite
bin/devhub
```

Compile-check the suite:

```bash
simple compile tests/standalone_suite_check.spl --format=smf -o standalone_suite_check.smf
```

Dev Server loads `config/dev_server/developer_server_policy_v1.sdn` from the current directory. From an extracted native bundle that includes Dev Server, run `bin/simple-dev-server policy-check` at the bundle root. On Windows the executable is `bin/simple-dev-server.exe`.

Native packaging uses the SDK-owned mail delivery and spool admission modules from `src/app/mail_server/` and the gateway's SCV field validators from `src/compiler/80.driver/scv/scv_config_fields_v1.spl`. It checks out these build inputs and `src/lib` at the release tag selected by the compiler download step.

## Layout

```
src/app/    llm_caret, scv, orchestrator, devhub, dev_server
packages/   per-component package manifests
bin/        launchers
config/     container and interface configs, examples
test/       unit, integration, system and smoke specs, and specs_not_in_ci.txt
tests/      standalone suite check
doc/        research, plans, specs
```

## Testing

The released compiler has no `test` command and does not build `std.spec`.
`scripts/native_specs.shs` therefore turns specs into plain modules: each `it`
becomes a function and each matcher the comparison it stands for. An assertion
it does not know stops the conversion. CI builds the result with the released
compiler and runs it.

- A green CI does not mean that every spec ran. `test/specs_not_in_ci.txt` lists
  the others with the reason, and CI prints how many each kind has. Every spec
  that is not listed runs.
- Some specs start a Simple program from source. The released compiler can do that
  (`simple run file.spl`), but it compiles every imported module again at each
  start: over 10 minutes for `src/app/scv/main.spl`. CI therefore builds the SCV
  and DevHub programs once and gives them to the specs that start them. Specs
  that start any other program are listed as not run.
- A job needs exit code 0 and a verdict line that counts every example. CI also
  builds one spec with a wrong expectation and requires it to fail.
- **The Windows specs have never passed in CI:** those of the stop control and of
  the `.cmd` launchers. Their workflow, `stop-control.yml`, has had no green run,
  and it starts only when its files change. A commit without a red Stop control is
  therefore no proof for them. State and causes:
  `doc/08_tracking/bug/windows_specs_have_no_passing_run_2026-12-30.md`.
  All other specs that run, run on Linux.
- The job `Every spec group succeeded` is green only after a run of all Linux
  groups. It is red if somebody started only some groups, and if a signed SCV
  attestation replaced the specs.
- An example that calls `pending` or `skip` is printed as `SKIPPED` and counted
  separately, not as a pass.

With a Simple build that has the `test` command (the interpreter from an
[ormastes/simple](https://github.com/ormastes/simple) checkout), one spec runs with:

```bash
simple test test/01_unit/app/dev_server/policy_and_swa_host_spec.spl
```

## Screenshots

| Caret Suite and DevHub | Orchestrator and Smux |
|---|---|
| ![Caret Suite](doc/screenshots/caret_devhub_liquid_dark.png) | ![Orchestrator](doc/screenshots/orchestrator_smux_aqua_light.png) |

## License

Apache-2.0 - see [LICENSE](LICENSE).
