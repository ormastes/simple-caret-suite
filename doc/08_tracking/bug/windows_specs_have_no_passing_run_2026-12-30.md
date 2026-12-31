# The Windows specs have no passing run

- **Id:** windows_specs_have_no_passing_run_2026-12-30
- **Severity:** P1: the stop control on Windows is not proven by any CI run
- **Status:** open

`stop-control.yml` builds and runs the specs of the group `windows` in
`test/spec_areas.txt`:

- `test/01_unit/app/llm_caret/pane_backend_spec.spl`
- `test/03_system/app/llm_caret/feature/caret_session_stop_spec.spl`
- `test/03_system/app/llm_caret/feature/caret_stop_control_spec.spl`
- `test/03_system/app/llm_caret/feature/launchers_windows_spec.spl`

None of its runs has been green. The workflow starts only when its files change, so later
commits show no red mark. That is not a pass.

| Run | Compiler | What stopped it |
|---|---|---|
| 52653199692 | rc.86 | the link did not find llvm-mingw, `native_windows_llvm_mingw_folder_not_found_2026-12-30.md`; the workflow sets the folder now |
| 52693883806 | rc.86 | the build reached its limit of 17,400 s with 1,392 of 1,440 modules, and had already reported `tagged Any addition requires the admitted core-c-bootstrap runtime owner` |

Open:

- The build needs `SIMPLE_NATIVE_RUNTIME_BUNDLE=core-c-bootstrap` or typed additions in
  the library. Not tried on Windows yet.
- The time. Modules imported: `pane_backend_spec` 800, `caret_session_stop_spec` 1,196,
  `caret_stop_control_spec` 1,462. Splitting the group alone does not solve it.

After a green run: close this record and remove the lines that name it in `README.md`,
`test/specs_not_in_ci.txt` and `scripts/ci/spec_groups.shs`.
