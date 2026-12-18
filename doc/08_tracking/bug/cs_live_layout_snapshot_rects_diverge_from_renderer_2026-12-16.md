# cs live mouse layout: roster/terminal rects diverge from the rendered split

- **Id:** cs_live_layout_snapshot_rects_diverge_from_renderer_2026-12-16
- **Severity:** P3
- **Status:** closed (fixed)
- **Found by:** lane T2 (cs header click affordance), 2026-12-16

## Symptom

`_cs_live_layout_snapshot` (`src/app/llm_caret/cs_main.spl`) places the roster
and terminal hit rects at `roster_w = cols / 3` (`cols / 2` at <= 48 cols), but
the renderer splits the frame at `_left_width(cols) = cols * 2 / 5`
(`src/app/llm_caret/cs_dashboard.spl`, min `CS_LEFT_MIN_COLS`). The terminal
rect width comes from `cs_agent_area` (renderer geometry) while its x comes
from the snapshot's own `cols / 3`, so at 120 cols the rect starts at 40 while
the drawn pane starts at 49. Clicks/wheel between those columns are routed to
the agent pane (and forwarded with wrong pane-relative coordinates) although
they land on the dashboard; the roster rect also ends 8 columns early.

## Fix direction

Derive the snapshot rects from the renderer's geometry owner (`_left_width` /
`cs_agent_area`, exported) instead of recomputing spans in cs_main, as the
header buttons already do via `cs_header_buttons`. Pin it with a cs_main_spec
example comparing a rect edge to the divider column in `cs_frame_rows`.

## Fix (2026-12-16, lane T2)

`_cs_live_layout_snapshot` now takes the split from `cs_agent_area`:
`term_x = cols - pane_w`, `roster_w = term_x - 1`; below `CS_SPLIT_MIN_COLS`
the roster is full width and there is no pane rect. Pinned by cs_main_spec
"places the roster and terminal rects on the rendered split".

## Windows Verification Receipt (2026-12-18)

- **Host / Env:** `windows_x86_64` (PowerShell 5.1)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@cf4b9917321f30670b45577a0c845f00dc506fce` overlaid on `ormastes/simple@2eb09ba36368fb74c08f7827305791f27e9fbb76` (`origin/release/1.0.0`)
- **Spec:** `test/01_unit/app/llm_caret/cs_main_spec.spl` -> `SPEC FILE VERDICT: test/01_unit/app/llm_caret/cs_main_spec.spl outcome=OK declared>=31 executed=31 passed=31 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 31 total, 31 passed, 0 failed`, includes `"places the roster and terminal rects on the rendered split"`).
- **Closure:** Closed as `fixed` under Tracking v2 §9 (`allowed_common_global`, `applicability=common`, `confidence=reviewed`).
