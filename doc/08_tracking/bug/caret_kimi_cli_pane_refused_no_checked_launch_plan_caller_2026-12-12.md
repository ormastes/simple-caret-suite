# Kimi CLI panes are refused because build_checked_agent_launch_plan_v1 has no product caller

Status: verification_pending (P2)
Date: 2026-12-12

## Symptom

Kimi CLI panes are refused. The mode they need is produced only by
`build_checked_agent_launch_plan_v1` (`src/app/llm_caret/agent_plan.spl`), and
no product code calls it: `git grep` over `src/` finds the definition and its
export only.

## Acceptance

A product launch path calls the checked builder and a Kimi pane launches. No
spec yet.

## Windows Verification Receipt (2026-12-17)

- **Host:** native Windows (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@1a70b89` overlaid on `ormastes/simple@03f158655a4` (`origin/release/1.0.0`)
- **`test/02_integration/app/caret_kimi_cli_alias_spec.spl` (`# @tag:unix`):**
  - `SPEC FILE VERDICT: test/02_integration/app/caret_kimi_cli_alias_spec.spl outcome=ERROR declared>=3 executed=3 passed=2 failed=1 skipped=0 blocked=0 dropped=0` (`Results: 3 total, 2 passed, 1 failed`)
  - Passed (2): `refuses extra arguments before probing a missing binary`, `leaves ordinary requests independent of an absent Kimi binary`
  - Failed (1): `keeps the alias prompt distinct across an intervening Claude process` -> `semantic: test/02_integration/app/caret_kimi_cli_alias_spec.spl:134:13: called unwrap on Err: agent-cli-direct-executable-required`
- **`test/03_system/app/llm_caret/caret_workbench_prod_spec.spl`:**
  - `SPEC FILE VERDICT: test/03_system/app/llm_caret/caret_workbench_prod_spec.spl outcome=ERROR declared>=4 executed=4 passed=2 failed=2 skipped=0 blocked=0 dropped=0` (`Results: 4 total, 2 passed, 2 failed`)
  - Passed (2): `makes the pane's child the managed agent and shows its transformed output`, `refuses a launch it cannot seat, leaving no child behind`
  - Failed (2):
    - `starts a Kimi task through the checked CLI and refuses extra flags before launch`: `expected false to equal true` (rendered grid showed `No session selected`)
    - `delivers distinct checked Kimi plans across an intervening Claude pane`: `expected false to equal true` / `expected [false, false, false] to equal [true, true, true]`
- **Windows POSIX-only fixture / security-gate blocker:**
  - Both specs supply the POSIX `/bin/sh` script `test/fixtures/caret_workbench/kimi_pane_probe.shs` as `kimi_path` (`caret_kimi_cli_alias_spec.spl` is also tagged `# @tag:unix` and calls `process_run_bounded("/bin/sh", ...)`).
  - `src/app/llm_caret/workbench/pane_team.spl:133-134` intentionally enforces `if sosix_platform() == "windows" and not kimi_executable.lower().ends_with(".exe"): return Err("agent-cli-direct-executable-required")`, rejecting `.shs` script stubs on Windows without weakening the security check. No `src/os` files were modified.
