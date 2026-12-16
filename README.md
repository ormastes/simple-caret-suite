# Simple Caret Suite (`simple-caret-suite`)

Standalone destination repository for the Simple Caret Suite ecosystem cohort:
- **Caret** (`src/app/llm_caret/`, 954 files) — Multi-agent TUI dashboard (`cs_main.spl`), Caret messaging/hooks/MCP/plugins (`main.spl`), provider wrappers, and workbench.
- **SCV Gateway** (`src/app/scv/`, 79 files) — Source control verification gateway (`main.spl`, `gateway_main.spl`) and checkpoint/store adapters.
  > Note: Core compiler SCV (`src/compiler/80.driver/scv/`, 191 files) stays owned in `ormastes/simple`.
- **Orchestrator** (`src/app/orchestrator/`, 49 files) — Multi-host / container / remote pane execution coordinator (`main.spl`).
- **DevHub** (`src/app/devhub/`, 83 files) — Developer hub (`main.spl`), integration test framework (`itf`), storage/wiki/mail/project submission adapters.
- **Dev Server** (`src/app/dev_server/`, 13 files) — Developer server services and archive hosting (`main.spl`).

## Provenance

- **Donor Repository:** `https://github.com/ormastes/simple`
- **Donor Branch:** `release/1.0.0`
- **Donor Commit:** `8e3dd3504bc1cf4c263bd4ae5073d56bcc874e1e` (0 diffs on extracted suite paths since `49f747e0fc7f3fea1413be853eefc3529284ce33`)
- **Handoff Baseline:** `doc/03_plan/handoff_baseline_2026-12-16.sdn`
- **Parent Split Handoff Ledger:** `doc/03_plan/infra/ecosystem_presentation/repo_split_caret_cohort_handoff_2026-12-16.sdn` in `ormastes/simple`
- **Tracking Policy:** `doc/08_tracking/README.md` (new product issues in https://github.com/ormastes/simple-caret-suite/issues)

## Package Manifests

- Root suite manifest: `package.sdn`
- Member manifests:
  - `packages/simple-caret/package.sdn`
  - `packages/simple-scv/package.sdn`
  - `packages/simple-orchestrator/package.sdn`
  - `packages/simple-devhub/package.sdn`
  - `packages/simple-dev-server/package.sdn`

## Phase 1 Standalone SDK Verification (`rc-1.0.0-rc.74`, `linux-aarch64`)

Compiled from an external Pure-Simple `rc-1.0.0-rc.74` SDK checkout with outputs written outside the git tree:

| Check | Source | Exit | SMF SHA-256 |
|---|---|---:|---|
| Standalone suite contract check | `tests/standalone_suite_check.spl` | `0` | `0e3c7932ec44a871864060f21c01db56794245fb9f1a91381d15aadb29e24991` |
| Caret leaf module | `src/app/llm_caret/agent_plan.spl` | `0` | `ca49d8c1dfa49fbe8dbbeda8d07d15c481eb5e2d86f83a13c5582835370296e3` |
| SCV gateway leaf module | `src/app/scv/gateway_github_publish_contract_v2.spl` | `0` | `22bba6b23f1ebd1cd7ec8bb3833e623eed6f0720c81f437c7d613030982da8a5` |
| Orchestrator leaf module | `src/app/orchestrator/caret_session_codec_v1.spl` | `0` | `94321de3fc449a280f92d736d08ea53c611f89a0be86774eb87e22e26ef171e7` |
| DevHub leaf module | `src/app/devhub/atlassian_site.spl` | `0` | `03e33f42373c55318c33146c419842311b4bbc68775d63070d177a7f8b75e460` |
| Dev Server leaf module | `src/app/dev_server/types_v1.spl` | `0` | `004fcb0ebbd58ef47d606a44ac0743b4b8945e806c057fd35273d52f3c0d5b75` |
| Deliberate arity error | `<external>/deliberate_fail.spl` | `1` | `HIR lowering error: function 'add_two' requires argument(s) b, but 1 were provided` |

Example compile command from installed SDK root (`$SDK_ROOT`):
```sh
(cd "$SDK_ROOT" && bin/simple compile /path/to/simple-caret-suite/tests/standalone_suite_check.spl --format=smf -o /tmp/standalone_suite_check.smf)
```

> **Phase 2 Note:** Phase-3b `native-build` enforces `SCV-E-ADMISSION` (`source-inventory-scope-unsupported`) on external checkouts outside `ormastes/simple`, and full `main.spl` native builds depend on extracting shared SDK contracts (`version_manifest.spl`, `email_config_sdn.spl`, `distributed_grant_verification_v2.spl`, `multimodal_*`, and `compiler.driver.scv.*` boundaries) before legacy deletion in Phase 2.

## Visual Gallery

All captures are `1280x800` Pure-Simple Engine2D renders featuring bespoke `studio_icon_catalog_v2` icons (`caret_suite`, `devhub`, `orchestrator`, `smux`, `scv`), `100%` opaque content wells with `0px` interior blur, closed-form DHO spring physics (`85-185ms` settle, `0%` opacity overshoot), and WCAG AAA body contrast (`>= 16.5:1`).

### Caret Suite & DevHub

| Theme | Preview |
|---|---|
| **Liquid Dark** | ![Caret Suite and DevHub Liquid Dark](doc/screenshots/caret_devhub_liquid_dark.png) |
| **Aqua Light** | ![Caret Suite and DevHub Aqua Light](doc/screenshots/caret_devhub_aqua_light.png) |
| **Aqua Dark** | ![Caret Suite and DevHub Aqua Dark](doc/screenshots/caret_devhub_aqua_dark.png) |

### Orchestrator & Smux Multiplexer

| Theme | Preview |
|---|---|
| **Liquid Dark** | ![Orchestrator and Smux Liquid Dark](doc/screenshots/orchestrator_smux_liquid_dark.png) |
| **Aqua Light** | ![Orchestrator and Smux Aqua Light](doc/screenshots/orchestrator_smux_aqua_light.png) |

