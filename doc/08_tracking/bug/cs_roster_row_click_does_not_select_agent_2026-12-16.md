# cs roster row click does not select the agent (2026-12-16)

Found in the tmux live check (lane T1). With mouse tracking on, an SGR left click
(`ESC[<0;10;3M` + `m`) on roster row 3 (`*1 a1  claude`, with three agents running and a3 selected)
leaves the selection unchanged; the same click inside the agent pane focuses the terminal (`focus: terminal id5`).
`route_mouse_event_v1` (src/app/llm_caret/workbench/mouse_router.spl) handles only
wheel scroll for the roster rect; Press/Release have no roster branch.

Expected: clicking a roster row selects that agent (like Ctrl+G n/p).
Reproduce: launch three stub agents in `cs`, click a non-selected roster row (a1 is screen row 3, a2 row 4).
Status: closed (fixed).

## Fix log

- 2026-12-16 (`b7dd0b1`, `ormastes/simple#17868`): implemented roster-row Press
  selection (`CaretUiActionV1.SelectRosterRow`) in `mouse_router.spl` / `cs_main.spl`
  and added unit coverage under `describe "cs roster row click"` in
  `test/01_unit/app/llm_caret/cs_main_spec.spl`.
- 2026-12-17 Worker 2B verification receipt (Windows overlay
  `ormastes/simple@283cdc5d3bf`, `simple-local-20261205-lazyjit-beta.exe`):
  `test/01_unit/app/llm_caret/cs_main_spec.spl` ->
  `outcome=OK declared>=31 executed=31 passed=31 failed=0 skipped=0 blocked=0 dropped=0`
  (all 4 `cs roster row click` Press selection tests passing). Synced stale `open`
  tracking status to `fix-implemented-verification-pending`.
- 2026-12-18 Lane D Windows verification (`simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce`
  overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76`, `simple-local-20261205-lazyjit-beta.exe`,
  `SIMPLE_LIB=src`, `windows_x86_64`): `test/01_unit/app/llm_caret/cs_main_spec.spl` ->
  `SPEC FILE VERDICT: test/01_unit/app/llm_caret/cs_main_spec.spl outcome=OK declared>=31 executed=31 passed=31 failed=0 skipped=0 blocked=0 dropped=0`
  (`Results: 31 total, 31 passed, 0 failed`, all `cs roster row click` examples passing).
  Closed as `fixed` under Tracking v2 §9 (`allowed_common_global`, `applicability=common`, `confidence=reviewed`).
