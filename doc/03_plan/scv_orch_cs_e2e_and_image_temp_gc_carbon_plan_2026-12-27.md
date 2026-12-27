# Carbon Plan: SCV, Orchestrator, and CS End-to-End Verification & Image-Temp GC (2026-12-27)

## Order & Memory Safety
Executed sequentially **`0 → 1 → 3 → 2`** on a 60 GiB host while pane `%3` compiles `cs` (`--threads 1`, clamp ON) and pane `%1` holds `relsdk.slice`:
- **Phase 0:** Close landed sessions (`%2` / PR #78, `%4` / PR #79).
- **Phase 1 (Task 1 — SCV):** Read live repo objects through `scv-gateway-read` (`127.0.0.1:24322`), run real isolated CI (`compile` via `simple native-build --threads 1`, `lint`, `exec`) on `scv-gateway-publish` (`127.0.0.1:24321`), Ed25519-sign attestation, verify `scv gateway ci verify-attestation` emits `skip_ci: true`, verify tamper checks fail closed, and report exact GitHub Actions bypass wiring status.
- **Phase 2 (Task 3 — Orchestrator + Container + Image-Temp GC):** Add `cs_container_image_gc_v1.spl` and wire `cs_container_close_with_image_gc_v1` in `cs_container_lifecycle_v1.spl`:
  1. On close, delete all working task data (`attempt_dir`, owned `worktree`, `stderr`, container).
  2. Move the task's working image file/dir into `image-temp` (`SIMPLE_CS_IMAGE_TEMP_DIR` or `<store_root>/image-temp`).
  3. Enforce `max_bytes` cap (default **10 GiB = `10737418240`**, override via `SIMPLE_CS_IMAGE_TEMP_MAX_BYTES`), deleting entries strictly oldest-first (`mtime_secs`, lexical `name`) until `bytes_after <= max_bytes`, refusing symlink escapes fail-closed.
  4. Prove live inside a Podman container via `simple` compiling & executing Hello World, then closing + quarantining + evicting cleanly with zero container/worktree residue.
- **Phase 3 (Task 2 — CS + `smux` + `agy`):** Verify live `cs_server` (`127.0.0.1:8317`) session binding for `agy`, launch `smux` PTY pane running `agy`, verify capture/alive/cleanup, and surface any required interactive login/pairing steps honestly.

## Ownership
All edits stay strictly in `ormastes/simple-caret-suite` (`src/app/llm_caret/`). No frozen compatibility copies or unrelated dirty files in `ormastes/simple` are modified.
