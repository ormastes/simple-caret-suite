# Carbon Plan — Caret Suite (`cs`) Local Container & Remote Linux Host Container (2026-12-26)

**Date:** 2026-12-26 (KST)
**Baseline:** `ormastes/simple-caret-suite` `main` @ `70d0ace889b65da084882152bccb25a7e379b85f` (PRs #69, #70) · `ormastes/simple` `release/1.0.0` (PR #21078, `238846b1d28bba22378b29e6370bc6e9edcbfe4e`)
**Primary Host (A):** `yoonnewxeon` / `xeon-64thread.home.arpa` (`192.168.1.129`, Linux x86_64, rootless Podman `5.7.0`)
**Related Plans:**
- [Sky Dive Plan (2026-12-26)](/home/yoon/skydive-plan-20261226.md)
- [Carbon Review & Replan (2026-12-14)](caret_suite_tui_and_container_orchestrator_carbon_review_replan_2026-12-14.md)
- [System Spec Manual (O01–O10)](../../../06_spec/03_system/app/orchestrator/feature/worker_auto_registration_system_spec.md)

---

## 1. Zero-Duplication Carbon Ownership Mapping

| Track / Seam | Canonical Owner | Carbon Pack Impact | Notes |
|---|---|---|---|
| Machine policy & auto-registration registry | `ormastes/simple`: `src/lib/common/config_core/server_policy_types_v1.spl`, `src/lib/common/contracts/orchestration/worker_auto_registration_v1.spl`, `src/lib/nogc_sync_mut/orchestration/worker_auto_registry_v1.spl` | Landed (PR #21078) | `0` further `src/lib/**` or `src/compiler/**` churn required |
| Local container execution (`cs`) | `simple-caret-suite`: `src/app/llm_caret/cs_container.spl`, `cs_container_lifecycle_v1.spl` + `std.nogc_sync_mut.container_session.podman_session_v1` | App only | Deterministic `cs-<session>-<agent>` naming, RO repo mount, RW workspace mount, `--rm` + explicit reap |
| Controller / CLI / SSH gateway | `simple-caret-suite`: `src/app/orchestrator/{main,command,help_v1,caret_session_service_v1,worker_auto_channel_v1,worker_channel_stdio_v1,worker_auto_serve_v1}.spl` | App only (PRs #69, #70) | Fixed SSH `worker-channel-v1`, `--policy-file`, `--registry-file`, `--disable-direct-local`, `auto-*`, `pane-*`, `worker-systemd-unit` |
| Outbound worker agent | `simple-caret-suite`: `src/app/orchestrator/worker_auto_agent_v1.spl` | App only (PR #70) | Reads `--server-sdn` (no token in argv), checks `worker-auto-join` policy before connect, reboot rejoin without grant |
| Remote pane mux & writer lease | `simple-caret-suite`: `src/app/orchestrator/caret_pane_mux_v1.spl`, `src/app/llm_caret/workbench/remote_pane_writer_v1.spl` | App only | Single-writer lease, viewer denied for input/resize, bounded output ring, detach/reattach snapshot, `pane-recover` |

---

## 2. Track 1 — `cs` Opening a Local Container on `yoonnewxeon`

### Scope
1. Build native Linux x86_64 binaries from landed `main` + `ormastes/simple` `release/1.0.0` using Stage-4 pure-Simple `rc-1.0.0-rc.86` (`simple-runtime`, default `file -> obj` mode):
   - `simple-orchestrator` (`src/app/orchestrator/main.spl`)
   - `simple-worker-auto-serve` (`src/app/orchestrator/worker_auto_serve_v1.spl`)
   - `simple-worker-auto-agent` (`src/app/orchestrator/worker_auto_agent_v1.spl`)
   - `simple-caret` (`src/app/llm_caret/cs_main.spl`, attempted alongside orchestrator)
2. Verify offline rootless Podman (`L03` / `cs_container`):
   - Cached image `docker.io/library/alpine:3.20` with `--network=none`, `--read-only` root, read-only fixture mount, `--memory=128m`, `--pids-limit=64`.
   - Missing image with `--pull=never --network=none` fails cleanly without implicit pull (`exit 125`).
   - Verify `cs_container` / `podman_session_v1` acceptance canary leaves zero leaked `cs-*` containers.
3. Verify native `simple-orchestrator caret-serve` + `caret-client` + `simple-worker-auto-agent` end-to-end in an isolated `/tmp/orch-native-sys` root (`caret_native_loopback_spec.spl`, policy denial, grant + enrollment, redacted roster, link loss, reboot rejoin, drain/revoke persistence across restart, generation fencing, `systemd-analyze verify` on `worker-systemd-unit` output).
4. Deploy verified native binaries to `~/.local/share/simple-orchestrator/bin/`, keep rollback symlink `~/.local/bin/simple-orchestrator.dec8.bak`, atomically update `~/.local/bin/simple-orchestrator`, restart `simple-orchestrator-caret.service`, and verify live `status`, `hosts`, and `auto-roster yoon`.

---

## 3. Track 2 — `cs` Opening a Container on Another Linux Host

### Wave 2A — Localhost Real OpenSSH `worker-channel-v1` + Native Rehearsal
- Run an unprivileged throwaway `/usr/sbin/sshd` on `127.0.0.1:2299` with ED25519 host/client keys, pinned `known_hosts`, and `authorized_keys` forced command:
  `command="env SIMPLE_ORCHESTRATOR_WORKER_GATEWAY_CONFIG=... simple-orchestrator worker-channel-v1",no-port-forwarding,no-agent-forwarding,no-X11-forwarding,no-pty`
- Send a real framed `LocalGatewayHeaderV1` `worker-roster` request via `/usr/bin/ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o IdentitiesOnly=yes -o ForwardAgent=no -o ClearAllForwardings=yes` and assert exit `0` + redacted `worker-roster-reply` SDN.

### Wave 2B — Physical Second Linux Host on LAN (`O01–O10` + Remote Container)

#### Observed LAN Linux Peer Inventory from `yoonnewxeon` (2026-12-26, read-only)

| Hostname | IP | TCP 22 | Observed ED25519 Host Key Fingerprint (unpinned; verify at console) |
|---|---|---|---|
| `amd-32thread-128gb.home.arpa` | `192.168.1.124` | Reachable | `SHA256:JLWJDuEH7dAVQ++mDFytE+HAx2dCstci8OliyDw6XB4` |
| `amd-32thread-192gb.home.arpa` | `192.168.1.130` | Reachable | `SHA256:OVUPUMIs62WCfmtzprwf/WboehZcDtlebfq1qjqiiTQ` |
| `arm64-20thread-stark.home.arpa` | `192.168.1.117` | Reachable | `SHA256:YT7DxbMuiqEtnnYJ05MFaGwvjfTml3ffhsiOfVM+9RY` |
| `arm64-14thread-thor.home.arpa` | `192.168.1.131` | Reachable | `SHA256:y1n1yu5SmsikMDhI167eoCtxxmZErPFGh+HNhvsEffs` |
| `xeon-12thread.home.arpa` | `192.168.1.120` | Timed out | — |
| `xeon-80thread.home.arpa` | `192.168.1.118` | Timed out | — |

#### Wave 2B Gate (`N01`/`N02` Prerequisites Currently Missing on `yoonnewxeon`)
1. Generate/install a dedicated management SSH keypair on `yoonnewxeon` (none currently exists under `~/.ssh/`, and no `ssh-agent` is running).
2. Verify the target peer's ED25519 fingerprint at its physical console and pin it in `~/.ssh/known_hosts` (none of the 4 peers are currently pinned).
3. Authorize the management public key on the selected peer (e.g., `amd-32thread-128gb.home.arpa` for same-arch `x86_64`, or build an `aarch64` binary for `stark`/`thor`).

#### Wave 2B Execution Steps (Once `N01`/`N02` Passes)
1. Confirm `ssh -o BatchMode=yes -o StrictHostKeyChecking=yes ... <target> "uname -s -m; podman --version"` returns cleanly.
2. Deploy `simple-worker-auto-agent`, `server-policy.sdn` (`allow_worker_auto_join: true`), and the rendered non-root `worker-systemd-unit` (`simple-worker-<id>.service`) to the peer.
3. Issue a one-use grant on `yoonnewxeon` bound to the console-verified host key fingerprint, start the peer agent pointing to the controller gateway over pinned SSH (`worker-channel-v1`), and verify `/hosts` / `auto-roster` shows both `Local` and the remote peer as `Ready`.
4. From `cs` on `yoonnewxeon`, open a container session pinned to the remote peer (`auto-launch-prepare` → remote rootless Podman run → `auto-launch-receipt` → `auto-launch-inspect`), attach via `pane-attach` / `pane-take-control` (confirming single-writer enforcement and second-writer denial), reboot the peer without interactive login, and confirm automatic rejoin under the same worker ID.
5. Verify revoke persistence across controller restart and generation fencing (§9) before marking Track 2 `PASS`.
