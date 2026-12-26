# Orchestrator Automatic Worker Registration System Spec (O01–O10, §6, §9)

Executable spec: [worker_auto_registration_system_spec.spl](../../../../../../test/03_system/app/orchestrator/feature/worker_auto_registration_system_spec.spl)

## Scope & Evidence Boundary

This SPipe manual describes the **real multi-process loopback TCP** system verification of the orchestrator controller (`worker_auto_serve_v1.spl`), standalone outbound worker agent (`worker_auto_agent_v1.spl`), durable registry (`worker_auto_registry_v1.spl`), pinned launch receipt store, interactive pane mux (`caret_pane_mux_v1.spl`), and CLI unit/SSH generators.

- **Verified by this spec:** real separate OS processes communicating over `127.0.0.1` ephemeral TCP with persisted `0600` SDN registry files, real subprocess exits, and full controller restart.
- **Not covered by this spec:** physical two-host LAN hardware acceptance (Xeon ↔ Windows/Linux over OPNsense DNS, real OpenSSH daemon, rootless Podman execution, and physical machine reboot).

## Scenarios Covered

### 1. Controller Auth & Direct-Local Policy (`O01`)
1. Spawn `worker_auto_serve_v1.spl` with `--disable-direct-local`, `--policy-file`, and `--registry-file`.
2. Verify `status` reports `ok: true`, `directLocalDisabled: true`, and `controllerGeneration: 1`.
3. Send requests with a wrong bearer token and wrong `controllerId`; both fail closed with `ok: false` and `code: "auth-failed"`.

### 2. Denied Policy & Redacted Roster (`O02`)
1. Spawn `worker_auto_agent_v1.spl` with an all-denied machine policy (`default_server_machine_policy_v1()`).
2. Confirm the agent exits non-zero with `code: "server-policy-denied:worker-auto-join"` before touching the controller.
3. Issue a one-use expiring enrollment grant bound to the worker host-key fingerprint and principal `["alice"]`.

### 3. Live Enrollment, Heartbeat, Link Loss & Reboot Rejoin (`O03–O05`)
1. Spawn `worker_auto_agent_v1.spl` with `boot-sys-1` and `grant-sys-1`.
2. Wait for `heartbeatSeq >= 1`; verify `alice` sees `Local` + `worker-b` (`Ready`, `lease_verified: true`) with no `listenAddr` or `token` leaked, while `bob` sees `Local` only.
3. Trigger clean disconnect via `--stop-file`; verify `worker-b` becomes `Unreachable` immediately and launch attempts fail with `worker-not-schedulable:Unreachable`.
4. Simulate worker reboot before interactive login by spawning a fresh agent process with `boot-sys-2` and an **empty** `grant_id`; verify `worker-b` rejoins automatically under the same identity (`entries.len() == 2`, `Ready`).

### 4. Pinned Launch, Receipts & Interactive Pane Mux (`O06–O07`)
1. Verify `auto-launch-prepare` rejects `local` (`direct-local-disabled`), unauthorized `bob` (`worker-principal-denied`), and duplicate `operation_uid` (`auto-launch-duplicate-uid`).
2. Prepare pinned launch `op-sys-1`, post worker execution receipt, and verify `auto-launch-inspect` returns matching `hostId`, `output`, and `exitCode: 0`.
3. Attach `alice-c1` and `alice-c2` via `pane-attach`; grant single writer lease to `alice-c1` via `pane-take-control`.
4. Verify second writer `alice-c2` is denied for both `pane-input` (`pane-input-unauthorized`) and `pane-resize` (`pane-resize-viewer-forbidden`).
5. Verify writer `alice-c1` input, resize (`120x40`), `pane-push` / `pane-output`, detach/reattach snapshot resync, and `pane-recover` (generation bumped to `2`, `activeWriters: 0`).

### 5. Drain, Revoke Persistence, Generation Fence & Shutdown (`O08–O10`, `§6`, `§9`)
1. Drain `worker-b` (`auto-drain`) and confirm launch fails with `worker-not-schedulable:Draining`; resume (`--resume`).
2. Revoke `worker-b` (`auto-revoke`), shut down controller 1, and start a fresh controller 2 on the same registry file.
3. Confirm `Revoked` persists and spawning a fresh worker agent fails with `worker-revoked` (no resurrection).
4. Advance controller generation to `2` (`auto-advance-generation`); confirm a stale generation `1` worker agent fails with `worker-controller-generation-mismatch`.
5. Confirm `worker-systemd-unit` renders a hardened non-root `multi-user.target` unit and `worker-ssh-argv` enforces `ClearAllForwardings=yes`.
6. Shut down controller 2, verify `server.sdn` is deleted and further TCP calls fail, while `cs_orchestrator_v1.spl` keeps the `Local (ready)` fallback.
