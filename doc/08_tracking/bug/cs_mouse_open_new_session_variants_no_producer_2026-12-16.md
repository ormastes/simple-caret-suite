# OpenNewSession / OpenHostPicker mouse actions have no producer in cs

- **Id:** cs_mouse_open_new_session_variants_no_producer_2026-12-16
- **Severity:** P3
- **Status:** fix-implemented-verification-pending (migrated to https://github.com/ormastes/simple-caret-suite/blob/5d8008526f9295ef502b924a0acc080f8f97f1d8/doc/08_tracking/bug/db/cs_mouse_open_new_session_variants_no_producer_2026-12-16.sdn)
- **Found by:** lane R3 (cs command sweep), 2026-12-16

## Symptom

`CaretUiActionV1.OpenNewSession` / `OpenHostPicker` (`workbench/mouse_router.spl:49-50`)
are built only by fixtures (`cso_03_tui_geometry_dialogs_mouse_spec.spl:119,125`,
`cso_08_stage_a_simulated_worker_spec.spl:190`). `_cs_live_layout_snapshot`
(`cs_main.spl`) returns `controls: []`, so a click never opens the dialogs; the
dead cs_main arms were deleted and a control carrying them would fall to
`case _: pass` (silent no-op). Ctrl+G c / Ctrl+G a / `/new-session` are the only openers.

## Options

Add a header affordance with hit controls (meets the round-2 acceptance "a click
opens the same dialog as Ctrl+G c / a"), or remove the variants and fixtures.

## Fix (2026-12-16, lane T2)

Header affordance chosen. `cs_header_buttons(cols)` (`cs_dashboard.spl`) is the
sole geometry owner: `[+new] [hosts]` right-anchored on header row 0 at
>= 60 cols, `[+new]` alone at 30..59, nothing below 30. `_header_row` paints
it at all four header sites. `_cs_live_layout_snapshot` (`cs_main.spl`) maps
the buttons to `CaretHitControlV1` (`topbar:new_session` -> `OpenNewSession`,
`topbar:host_picker` -> `OpenHostPicker`), and the live mouse match opens the
launcher / picker through `_cs_modal_open` (`_cs_mouse_action_modal`).

Evidence: `test/01_unit/app/llm_caret/cs_main_spec.spl` "cs header click
affordance" (4 examples) red -> green; SGR press/release scenario added to
`test/03_system/app/llm_caret/cs_launch_dialogs_pty_spec.spl`.

## Windows Verification Receipt (2026-12-18)

- **Host / Env:** `windows_x86_64` (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce` overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76` (`origin/release/1.0.0`)
- **Unit Spec:** `test/01_unit/app/llm_caret/cs_main_spec.spl` -> `SPEC FILE VERDICT: test/01_unit/app/llm_caret/cs_main_spec.spl outcome=OK declared>=31 executed=31 passed=31 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 31 total, 31 passed, 0 failed`, includes `"cs header click affordance"` and `"cs header buttons agree with the painted dashboard"`).
- **System Spec (`cs_command_sweep_system_spec.spl`):** `SPEC FILE VERDICT: test/03_system/app/llm_caret/cs_command_sweep_system_spec.spl outcome=ERROR declared>=1 executed=1 passed=0 failed=1 skipped=0 blocked=0 dropped=0` (POSIX `/bin/sh` + `/tmp/` usage and `cs_main.spl:1732` HIR lowering `[i64]` vs `[u8]` mismatch on seed).
- **System PTY Spec (`cs_launch_dialogs_pty_spec.spl`):** `SPEC FILE VERDICT: test/03_system/app/llm_caret/cs_launch_dialogs_pty_spec.spl outcome=BLOCKED declared>=1 executed=1 passed=0 failed=0 skipped=0 blocked=1 dropped=0` (`BLOCKED: /bin/sh missing`).
- **Status:** Kept `fix-implemented-verification-pending` pending Linux/POSIX PTY verification and `cs_main.spl:1732` seed HIR fix.

## Windows Verification Receipt — Wave 6 Lane 1 (2026-12-18)

- **Host / Env:** `windows_x86_64` (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@453b39e55012242e255e64e1ed74d73514dfe4c8` (`work/cs-main-u8-chunk-fix-20261218`) overlaid on `ormastes/simple@eece8fe81ef059a69274296b0695fe4ca2ad55de` (`origin/release/1.0.0`)
- **CLI Help (`cs_main.spl --help`):** exited `0` (`HELP_RC=0`, full help text printed, 0 HIR/runtime errors) after adding `_cs_text_to_u8` at `src/app/llm_caret/cs_main.spl:1735`.
- **Unit Spec (`cs_main_spec.spl`):** `SPEC FILE VERDICT: test/01_unit/app/llm_caret/cs_main_spec.spl outcome=OK declared>=32 executed=32 passed=32 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 32 total, 32 passed, 0 failed`, includes `_cs_text_to_u8` -> `_cs_split_sgr_mouse_bytes` test).
- **System Spec (`cs_command_sweep_system_spec.spl`):** `SPEC FILE VERDICT: test/03_system/app/llm_caret/cs_command_sweep_system_spec.spl outcome=BLOCKED declared>=1 executed=1 passed=0 failed=0 skipped=0 blocked=1 dropped=0` (`Results: 0 total, 0 passed, 0 failed, 1 blocked`, `BLOCKED: /bin/sh missing`, 0 HIR errors).
- **Status:** Kept `fix-implemented-verification-pending` until Linux PTY/`/bin/sh` execution.

## Linux verification (2026-12-23)

`cs_main_spec` 32/32 and the PTY dialogs spec 1/1 pass. The command sweep fails
because `simple run cs_main.spl` does not compile: `gui_renderer.spl` in
ormastes/simple has an E1003 error. Evidence:
`doc/08_tracking/evidence/bugclose_s2_2026-12-23.md`.
