# caret_workbench_e2e seam 2: smux_send_text fails on Windows (2026-11-10)

**Status:** verified (2026-12-17 native Windows run PASSED 2/2 with real `GOT:nonce8a41c` round-trip and `send_error == ""`). Previously open and masked by seam-1 `.shs` exec failure; seam 2 no longer reproduces on native Windows at `ormastes/simple@283cdc5d3bf` + `simple-caret-suite@9e874f2`.

## Symptom

`test/03_system/app/llm_caret/caret_workbench_e2e_spec.spl` example 1 fails
with `expected false to equal true` (actual-first matcher phrasing: a
`to_equal(true)` received `false`). Instrumented breadcrumbs show execution
reaches the teardown with every instrumented point green:

- seam 1: manager status `running`, both stub children real pids, stopped clean
- `smux_pane_spawn(s, w, p, "/bin/sh", ["-c", "while read l; do echo \"GOT:$l\"; done"])` -> `is_ok() == true`
- teardown: `process_is_running(pid) == false` for both manager children

The one un-instrumented `to_equal(true)` before the teardown is
`smux_send_text(s.id, w.id, p.id, NONCE + "\n").is_ok()` (line ~123).

## Isolation

A standalone replica (fresh smux session, same spawn + send) reports
`send_ok=true` and echoes the nonce fine — so the send path works in isolation
and fails only in the e2e's full context (two manager stub children alive +
the pane child). Suspect the interaction of the async-inherit manager children
with the piped pane child's stdin write on Windows, or a pane-service state
limit reached only with the full team attached.

## Evidence artifacts

- `build/nb/seam1_evidence.txt` (worktree run): `status=running ... [pid=16532
  started] [pid=22196 started] stopped=stopped/processes_stopped`
- breadcrumb probe: last crumb `6_running0=false running1=false`

The spec also lingers ~60 s after the failure: some child outlives the run
(the pane's `while read` sh if `smux_close_pane` misses it, or the reap wait
at process exit).

## Fix direction

Instrument `smux_send_text`'s error string in the spec (it returns
`Result<_, text>` — the e2e asserts `is_ok()` and discards the reason), then
trace the service-side write on Windows with a live team attached. Do not
weaken the oracle: the nonce round-trip is the point of seam 2.

## Windows Verification Receipt (2026-12-17)

- **Host:** native Windows (PowerShell 5.1, no WSL substitution)
- **Runtime:** `simple-local-20261205-lazyjit-beta.exe` (`SIMPLE_LIB=src`)
- **Overlay:** `simple-caret-suite@9e874f2` overlaid on `ormastes/simple@283cdc5d3bf`
- **Command:** `simple-local-20261205-lazyjit-beta.exe test test/03_system/app/llm_caret/caret_workbench_e2e_spec.spl --timeout 300`
- **Verdict:** `SPEC FILE VERDICT: test/03_system/app/llm_caret/caret_workbench_e2e_spec.spl outcome=OK declared>=2 executed=2 passed=2 failed=0 skipped=0 blocked=0 dropped=0` (`Results: 2 total, 2 passed, 0 failed`, duration 23 s, no 60 s teardown linger).
- **`smux_send_text` result:** `Ok` (`send_error == ""`).
- **Real nonce round-trip artifacts verified:**
  - `build/test-artifacts/caret_workbench/e2e_live_team.txt` (4840 B): contains `agents/alpha.md`, `agents/beta.md`, and `GOT:nonce8a41c`.
  - `build/test-artifacts/caret_workbench/e2e_live_team.html` (6548 B): contains `agents/alpha.md`, `agents/beta.md`, and `<pre class='pane-output' data-pane-id='id3' data-line-count='1'>GOT:nonce8a41c</pre>`.
