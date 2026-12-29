# SPipe: fleet_netboot

Goal: manage network boot, image maintenance and optional local storage for a venue fleet.
Status: implementation handoff. Physical and Windows rows are open, so the feature is not complete.

| AC | Criterion | Evidence | State |
|---|---|---|---|
| AC-1 | strict fleet and image documents | fleet_contract_power_v1_spec | pass (seed) |
| AC-2 | image import, canary, promote, rollback, verify, gc | fleet_lifecycle_v1_spec | pass (seed) |
| AC-3 | prepare, drain, fenced reset, signed receipts | both specs + QEMU lab 1-5 | pass (seed, QEMU) |
| AC-4 | local storage optional, required, forbidden | fleet_lifecycle_v1_spec + QEMU lab 6-8 | pass (seed, QEMU) |
| AC-5 | power requests and outcomes | fleet_contract_power_v1_spec | requests only; hardware open |
| AC-6 | Windows seat boots, resets and reports | none | blocked: todo 2901 |
| AC-7 | one physical board per provider | none | blocked: todo 2902, 2903 |
| AC-8 | guide, architecture, requirements, expert notes, todos | this change | done |

Red/green: six mutations each turned a check red: path filter, DHCP ignore, fence
readback, HMAC check, residue check (specs), and initiator-name binding (QEMU lab).
The name binding was a real defect: the first lab boot found it.

Binary: Rust seed `bin/simple`; no pure-Simple full CLI is deployed, so this is diagnostic-tier evidence.

Verify notes: spec documentation score 99/99 (gate), no blockers. Open warnings: the
`doc/06_spec` mirrors need `spipe-docgen`, which needs a full CLI; `simple lint` reports
MC-API-001 on public `i64` epochs, revisions, ports and target ids (as sibling
orchestrator modules do); no NFR document exists beyond the limits in the guide.

Pool alarm: fleet-pool-check (todo 2907 done), lifecycle spec 9/9. The boot lab passes 8/8 with the
seed and with the native fleet command, and has its own CI workflow (fleet-boot.yml).
