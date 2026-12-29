# Orchestrator fleet: expert notes

- Guide: `doc/07_guide/app/orchestrator_fleet.md`. Decisions: `doc/04_architecture/app/orchestrator_fleet.md`.
- Never bind an iSCSI initiator *name*: tgtd ORs it with the address list.
- State is saved as `allocating` before native effects; a retry fences whatever epoch is recorded.
- A receipt that fails authentication must change nothing. Only authentic bad news quarantines.
- `disks_seen` is empty until the first boot, then `none` or a serial list; the plan treats empty as unknown.
- The lifecycle spec uses `test/fixtures/fleet/fake_tgtadm.shs`. It cannot show ACL or I/O bugs; run the lab for any change in `fleet_volume_v1.spl` or `fleet_boot_v1.spl`.
- `tgtd` ignores SIGTERM. QEMU user networking makes every seat 127.0.0.1.
- `src/lib` is not in this repository: link or copy it from `ormastes/simple` and never commit it.
