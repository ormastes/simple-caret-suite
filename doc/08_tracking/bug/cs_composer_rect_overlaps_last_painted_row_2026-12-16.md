# cs live mouse layout: composer rect overlaps the last painted pane row

- **Id:** cs_composer_rect_overlaps_last_painted_row_2026-12-16
- **Severity:** P3
- **Status:** closed (fixed)
- **Found by:** lane T3 (cs header/remote rows), 2026-12-16

## Symptom

`_cs_live_layout_snapshot` (`src/app/llm_caret/cs_main.spl`) sets
`composer_h = 3`, but the frame paints only a help bar and the input line below
the body (2 rows). The composer rect therefore covers the last body row, and
the router lets the composer win a Press (`workbench/mouse_router.spl`), so a
click on that last pane/roster row never reaches the terminal or roster.

## Fix direction

Size the composer rect from the renderer's chrome rows (help bar is not
composer) or derive it from `CS_CHROME_ROWS`; pin with a cs_main_spec example
clicking the last painted body row.

## Fix log

2026-12-16 lane T5: composer rect height now comes from `cs_composer_rows` (cs_dashboard.spl), the renderer-owned count of rows painted below the body (2, or 1 in the single-column frame). Pinned by cs_main_spec "cs composer rect equals the painted composer rows".

## Windows Verification Receipt (2026-12-18)

- **Host / Env:** `windows_x86_64` (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce` overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76` (`origin/release/1.0.0`)
- **Spec:** `test/01_unit/app/llm_caret/cs_main_spec.spl` -> `SPEC FILE VERDICT: test/01_unit/app/llm_caret/cs_main_spec.spl outcome=OK declared>=31 executed=31 passed=31 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 31 total, 31 passed, 0 failed`, includes `describe "cs composer rect equals the painted composer rows"`).
- **Closure:** Closed as `fixed` under Tracking v2 §9 (`allowed_common_global`, `applicability=common`, `confidence=reviewed`).
