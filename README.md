<p align="center"><img src="https://raw.githubusercontent.com/ormastes/simple/release/1.0.0/assets/brand/simple-iceman.svg" width="72" alt="Simple"></p>

# Simple Caret Suite

Multi-agent terminal workbench and developer tooling written in [Simple](https://github.com/ormastes/simple): Caret, SCV gateway, orchestrator, DevHub and dev server.

Part of the [Simple](https://github.com/ormastes/simple) ecosystem ([Simple language](https://github.com/ormastes/simple), [simply](https://github.com/ormastes/simply)).

## Components

| Component | Path | Entry point |
|---|---|---|
| Caret - multi-agent TUI/GUI workbench, messaging, hooks, MCP, plugins | `src/app/llm_caret/` | `cs_main.spl`, `main.spl` |
| SCV gateway - source control verification gateway | `src/app/scv/` | `main.spl` |
| Orchestrator - multi-host / container / remote pane execution | `src/app/orchestrator/` | `main.spl` |
| DevHub - developer hub, integration test framework, storage/wiki/mail adapters | `src/app/devhub/` | `main.spl` |
| Dev Server - developer services and archive hosting | `src/app/dev_server/` | `main.spl` |

Each component has its own manifest under `packages/`; the suite manifest is `package.sdn`.
Core compiler SCV code stays in [ormastes/simple](https://github.com/ormastes/simple).

## Status

Early (v0.1.0). Requires a Simple toolchain (`simple`).

## Quick start

Launcher scripts live in `bin/` (`caret`, `caret_suite`, `devhub`, `smux`; `.cmd` variants for Windows):

```bash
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
test/       unit, integration, system and smoke specs
tests/      standalone suite check
doc/        research, plans, specs
```

## Testing

```bash
simple test test/01_unit
```

## Screenshots

| Caret Suite and DevHub | Orchestrator and Smux |
|---|---|
| ![Caret Suite](doc/screenshots/caret_devhub_liquid_dark.png) | ![Orchestrator](doc/screenshots/orchestrator_smux_aqua_light.png) |

## License

Apache-2.0 - see [LICENSE](LICENSE).
