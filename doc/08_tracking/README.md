# Tracking — `simple-caret-suite`

Use this repository's SDN files as the record of product work. Run the Simple tracking commands from this checkout.

- Bugs use the [base snapshot](bug/bug_db.sdn) and [per-bug SDN shards](bug/db/). Keep both paths when using the Simple tracking commands.
- Todos use [the todo database](todo/todo_db.sdn).
- Feature requests use [the feature database](feature/feature_db.sdn).

Use [GitHub Issues](https://github.com/ormastes/simple-caret-suite/issues) for external reports and link them from the local records.

## Provenance & Parent Split Boundary

- **Donor paths in `ormastes/simple` (`release/1.0.0` @ `8e3dd3504bc1cf4c263bd4ae5073d56bcc874e1e`):**
  - `src/app/llm_caret/` (954 files)
  - `src/app/devhub/` (83 files)
  - `src/app/scv/` (79 files — gateway and store only; compiler SCV `src/compiler/80.driver/scv` stays in `ormastes/simple`)
  - `src/app/orchestrator/` (49 files)
  - `src/app/dev_server/` (13 files)
  - `bin/{caret,caret_suite,caret_suite.cmd,devhub,devhub.cmd,smux,smux.cmd}`
  - `config/container/caret_agent.Containerfile`, `config/examples/scv_gateway_*.sdn`, `config/interface/pilots/{caret_messaging,scv_config}`
- **Handoff ledger in `ormastes/simple`:** `doc/03_plan/infra/ecosystem_presentation/repo_split_caret_cohort_handoff_2026-12-16.sdn`
- **Historical tracking records in `ormastes/simple`:**
  - `208` sharded bug entries in `doc/08_tracking/bug/db/` and `96` hits in `doc/08_tracking/todo/todo_db.sdn` reference Caret, DevHub, Orchestrator, or SCV.
  - Compiler/runtime/bootstrap SCV items (`src/compiler/80.driver/scv`, `stage2-build-input-app-dirs`, `P5-S0`/`P5-S2` compiler gates) stay owned in `ormastes/simple`.
  - Release-1.0.0 `plan12` P5-S1/S2/S5 product fixes that still touch legacy paths before Phase 2 deletion must carry `Allow-Frozen-Legacy-Update: <id>` in `ormastes/simple` and forward-port commits here.

## Phase 2 Prerequisites (Before Legacy Source Deletion in `ormastes/simple`)

1. Extract shared compiler/SDK contract modules out of `src/app/devhub/` and `src/app/llm_caret/` into `ormastes/simple` shared library paths:
   - `src/app/devhub/version_manifest.spl` (imported by `src/app/pkg/` and `src/app/release/`)
   - `src/app/devhub/email_config_sdn.spl` (imported by `src/app/mail_credentials/`)
   - `src/app/llm_caret/workbench/distributed_grant_verification_v2.spl` (imported by `src/app/buildrunner/`)
   - `src/app/llm_caret/{multimodal_types,image_profile,image_completion,image_format,config}.spl` (imported by `src/app/image_to_markdown/` and `src/app/spipe/image_read/`)
   - `src/app/llm_caret/workbench/{key_resolver,session_source}.spl` (imported by `src/app/editor/profile_plan.spl`)
2. Qualify external-checkout `native-build` SCV admission and Stage-4 CLI packaging for the suite entrypoints (`caret`, `cs`, `orchestrator`, `itf`, `scv`, `dev_server`).
